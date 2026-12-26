"""Tests against a real YOURLS server. These need docker-compose.yml to be running."""

import os
import sys
import uuid
from unittest.mock import patch

import pytest
import requests

from yourls import (
    YOURLSClient,
    YOURLSHTTPError,
    YOURLSKeywordExistsError,
    YOURLSNoLoopError,
    YOURLSNoURLError,
    YOURLSURLExistsError,
)
from yourls.__main__ import main

pytestmark = pytest.mark.skipif(
    "YOURLS_URL" not in os.environ, reason="YOURLS_URL is not set"
)


@pytest.fixture(scope="session")
def yourls_url():
    url = os.environ["YOURLS_URL"]

    # The Docker image doesn't create the database tables. This does nothing if
    # they already exist.
    response = requests.post(f"{url}/admin/install.php", data={"install": "1"})
    response.raise_for_status()

    return url


@pytest.fixture(
    params=[
        # YOURLS generates the signature from the username and YOURLS_COOKIEKEY.
        pytest.param(
            {"signature": "42b8f3ea80b7e17697e5f6b156490782"},
            id="signature",
        ),
        pytest.param(
            {"signature": "42b8f3ea80b7e17697e5f6b156490782", "timed_signature": True},
            id="timed-signature",
        ),
        pytest.param({"username": "user", "password": "hunter2"}, id="password"),
    ]
)
def yourls(request, yourls_url):
    return YOURLSClient(f"{yourls_url}/yourls-api.php", **request.param)


@pytest.fixture
def shorturl(yourls):
    keyword = uuid.uuid4().hex
    return yourls.shorten(
        f"http://example.com/{keyword}", keyword=keyword, title="Example"
    )


def test_shorten(yourls, yourls_url):
    keyword = uuid.uuid4().hex
    url = f"http://example.com/{keyword}"

    shorturl = yourls.shorten(url, keyword=keyword, title="Example")

    assert shorturl.shorturl == f"{yourls_url}/{keyword}"
    assert shorturl.url == url
    assert shorturl.title == "Example"
    assert shorturl.clicks == 0
    assert shorturl.keyword == keyword


def test_shorten_url_exists(yourls, shorturl):
    with pytest.raises(YOURLSURLExistsError) as exc_info:
        yourls.shorten(shorturl.url)

    assert exc_info.value.url == shorturl


def test_shorten_keyword_exists(yourls, shorturl):
    with pytest.raises(YOURLSKeywordExistsError) as exc_info:
        yourls.shorten(f"{shorturl.url}/other", keyword=shorturl.keyword)

    assert exc_info.value.keyword == shorturl.keyword


def test_shorten_nourl(yourls):
    with pytest.raises(YOURLSNoURLError):
        yourls.shorten("")


def test_shorten_shorturl(yourls, shorturl):
    with pytest.raises(YOURLSNoLoopError):
        yourls.shorten(shorturl.shorturl)


def test_expand(yourls, shorturl):
    assert yourls.expand(shorturl.keyword) == shorturl.url
    assert yourls.expand(shorturl.shorturl) == shorturl.url


def test_expand_missing(yourls):
    with pytest.raises(YOURLSHTTPError, match="short URL not found"):
        yourls.expand(uuid.uuid4().hex)


def test_url_stats(yourls, shorturl):
    requests.get(shorturl.shorturl, allow_redirects=False).raise_for_status()

    stats = yourls.url_stats(shorturl.keyword)

    assert stats.shorturl == shorturl.shorturl
    assert stats.url == shorturl.url
    assert stats.title == shorturl.title
    assert stats.date == shorturl.date
    assert stats.clicks == 1


def test_url_stats_missing(yourls):
    with pytest.raises(YOURLSHTTPError, match="short URL not found"):
        yourls.url_stats(uuid.uuid4().hex)


@pytest.mark.parametrize("filter", ["top", "bottom", "rand", "random", "last"])
def test_stats(yourls, shorturl, filter):
    links, stats = yourls.stats(filter=filter, limit=1)

    assert len(links) == 1
    assert stats == yourls.db_stats()


def test_stats_start(yourls, shorturl):
    links, _ = yourls.stats(filter="top", limit=2)

    assert yourls.stats(filter="top", limit=1, start=1)[0] == links[1:]


def test_stats_fewer_links_than_limit(yourls, shorturl):
    total_links = yourls.db_stats().total_links

    links, _ = yourls.stats(filter="last", limit=total_links + 1)

    assert len(links) == total_links


def test_stats_zero(yourls, shorturl):
    links, stats = yourls.stats(filter="top", limit=0)

    assert links == []
    assert stats == yourls.db_stats()


def test_wrong_credentials(yourls_url):
    yourls = YOURLSClient(f"{yourls_url}/yourls-api.php", signature="wrong")

    with pytest.raises(YOURLSHTTPError, match="Please log in"):
        yourls.db_stats()


def test_cli_shorten(set_defaults, capsys, yourls_url):
    keyword = uuid.uuid4().hex
    argv = [
        "",
        "--apiurl",
        f"{yourls_url}/yourls-api.php",
        "--username",
        "user",
        "--password",
        "hunter2",
        "shorten",
        f"http://example.com/{keyword}",
        "--keyword",
        keyword,
        "--title",
        "Example",
        "--simple",
    ]

    patch_argv = patch.object(sys, "argv", argv)

    with patch_argv:
        with pytest.raises(SystemExit):
            main()
        out, _ = capsys.readouterr()
        assert out == f"New: {yourls_url}/{keyword}\n"

        with pytest.raises(SystemExit):
            main()
        out, _ = capsys.readouterr()
        assert out == f"Exists: {yourls_url}/{keyword}\n"
