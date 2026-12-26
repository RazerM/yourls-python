import datetime
from unittest.mock import patch

import requests
from urllib3 import HTTPConnectionPool
from urllib3.exceptions import MaxRetryError

from yourls import DBStats, ShortenedURL, YOURLSAPIError, YOURLSURLExistsError
from yourls.__main__ import format_dbstats, format_shorturl


def test_cli(run_cli):
    args = ["shorten", "http://google.com"]
    patch_shorten = patch("yourls.core.YOURLSAPIMixin.shorten", autospec=True)

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 2
        assert "apiurl missing" in result.stderr
        assert mock_shorten.called == 0

    args = [
        "--apiurl",
        "http://example.com",
        "--username",
        "u",
        "shorten",
        "http://google.com",
    ]

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 2
        assert "authentication paremeters overspecified" in result.stderr
        assert not mock_shorten.called

    args = [
        "--apiurl",
        "http://example.com",
        "--timed-signature",
        "shorten",
        "http://google.com",
    ]

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 2
        assert "timed signatures require a signature" in result.stderr
        assert not mock_shorten.called


def test_command_help(run_cli):
    """Help for a command doesn't need an API URL."""
    args = ["shorten", "--help"]

    result = run_cli(args)
    assert result.exit_code == 0
    assert "Usage: cli shorten [OPTIONS] URL" in result.stdout


def test_shorten(run_cli):
    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "shorten",
        "http://google.com",
    ]

    shorturl = ShortenedURL(
        shorturl="http://example.com/abcde",
        url="http://google.com",
        title="Google",
        date=datetime.datetime(2015, 10, 31, 14, 31, 4),
        ip="203.0.113.0",
        clicks=0,
        keyword="abcde",
    )

    patch_shorten = patch(
        "yourls.core.YOURLSAPIMixin.shorten", autospec=True, return_value=shorturl
    )

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = f"New: {format_shorturl(shorturl)}\n"
        assert result.stdout == expected
        assert mock_shorten.call_count == 1

    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "shorten",
        "http://google.com",
        "--only-new",
    ]
    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = format_shorturl(shorturl) + "\n"
        assert result.stdout == expected
        assert mock_shorten.call_count == 1

    exists_error = YOURLSURLExistsError(
        "http://google.com already exists in database", url=shorturl
    )

    patch_shorten = patch(
        "yourls.core.YOURLSAPIMixin.shorten", autospec=True, side_effect=[exists_error]
    )

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 1
        assert result.stderr == "Error: http://google.com already exists in database\n"

    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "shorten",
        "http://google.com",
        "--simple",
    ]

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 0
        assert result.stdout == "Exists: http://example.com/abcde\n"

    error = YOURLSAPIError("Unknown error")

    patch_shorten = patch(
        "yourls.core.YOURLSAPIMixin.shorten", autospec=True, side_effect=[error]
    )

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 1
        assert result.stderr == "Error: Unknown error\n"


def test_shorten_switches(run_cli):
    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "shorten",
        "http://google.com",
        "--keyword",
        "keyword",
        "--title",
        "title",
    ]

    shorturl = ShortenedURL(
        shorturl="http://example.com/abcde",
        url="http://google.com",
        title="Google",
        date=datetime.datetime(2015, 10, 31, 14, 31, 4),
        ip="203.0.113.0",
        clicks=0,
        keyword="abcde",
    )

    patch_shorten = patch(
        "yourls.core.YOURLSAPIMixin.shorten", autospec=True, return_value=shorturl
    )

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 0

        assert mock_shorten.call_args[0][1] == "http://google.com"
        assert mock_shorten.call_args[1] == {"keyword": "keyword", "title": "title"}

    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "shorten",
        "http://google.com",
        "-k",
        "keyword",
        "-t",
        "title",
    ]

    with patch_shorten as mock_shorten:
        result = run_cli(args)
        assert result.exit_code == 0

        assert mock_shorten.call_args[0][1] == "http://google.com"
        assert mock_shorten.call_args[1] == {"keyword": "keyword", "title": "title"}


def test_expand(run_cli):
    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "expand",
        "http://example.com/abcde",
    ]

    patch_expand = patch(
        "yourls.core.YOURLSAPIMixin.expand",
        autospec=True,
        return_value="http://google.com",
    )

    with patch_expand as mock_expand:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = "http://google.com\n"
        assert result.stdout == expected
        assert mock_expand.call_count == 1

    error = YOURLSAPIError("Unknown error")

    patch_expand = patch(
        "yourls.core.YOURLSAPIMixin.expand", autospec=True, side_effect=[error]
    )

    with patch_expand as mock_expand:
        result = run_cli(args)
        assert result.exit_code == 1
        assert result.stderr == "Error: Unknown error\n"


def test_url_stats(run_cli):
    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "url-stats",
        "http://example.com/abcde",
    ]

    shorturl = ShortenedURL(
        shorturl="http://example.com/abcde",
        url="http://google.com",
        title="Google",
        date=datetime.datetime(2015, 10, 31, 14, 31, 4),
        ip="203.0.113.0",
        clicks=0,
        keyword="abcde",
    )

    patch_url_stats = patch(
        "yourls.core.YOURLSAPIMixin.url_stats", autospec=True, return_value=shorturl
    )

    with patch_url_stats as mock_url_stats:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = format_shorturl(shorturl) + "\n"
        assert result.stdout == expected
        assert mock_url_stats.call_count == 1


def test_stats(run_cli):
    args = ["--apiurl", "http://example.com/yourls-api.php", "stats", "top", "3"]

    links = [
        ShortenedURL(
            shorturl="http://example.com/abcde",
            url="http://google.com",
            title="Google",
            date=datetime.datetime(2014, 9, 8, 20, 30, 17),
            ip="203.0.113.0",
            clicks=789,
            keyword=None,
        ),
        ShortenedURL(
            shorturl="http://example.com/abc45",
            url="https://www.bbc.co.uk/news",
            title="BBC News",
            date=datetime.datetime(2014, 12, 19, 16, 26, 39),
            ip="203.0.113.0",
            clicks=1364,
            keyword=None,
        ),
        ShortenedURL(
            shorturl="http://example.com/123de",
            url="https://www.youtube.com",
            title="YouTube",
            date=datetime.datetime(2015, 10, 9, 5, 46, 27),
            ip="203.0.113.0",
            clicks=27,
            keyword=None,
        ),
    ]

    stats = DBStats(total_links=200, total_clicks=5000)

    patch_stats = patch(
        "yourls.core.YOURLSAPIMixin.stats", autospec=True, return_value=(links, stats)
    )

    with patch_stats as mock_stats:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = format_dbstats(stats) + "\n"
        for link in links:
            expected += format_shorturl(link) + "\n"

        assert result.stdout == expected
        assert mock_stats.call_count == 1

    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "stats",
        "top",
        "3",
        "--simple",
    ]

    with patch_stats as mock_stats:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = format_dbstats(stats) + "\n"
        expected += (
            "http://example.com/abcde\n"
            "http://example.com/abc45\n"
            "http://example.com/123de\n"
        )
        assert result.stdout == expected
        assert mock_stats.call_count == 1


def test_stats_switches(run_cli):
    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "stats",
        "bottom",
        "117",
        "--start",
        "23",
    ]

    patch_stats = patch(
        "yourls.core.YOURLSAPIMixin.stats",
        autospec=True,
        return_value=([], DBStats(0, 0)),
    )

    with patch_stats as mock_stats:
        result = run_cli(args)
        assert result.exit_code == 0

        assert mock_stats.call_args[1] == {
            "filter": "bottom",
            "limit": 117,
            "start": 23,
        }

    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "stats",
        "bottom",
        "117",
        "-b",
        "23",
    ]

    with patch_stats as mock_stats:
        result = run_cli(args)
        assert result.exit_code == 0

        assert mock_stats.call_args[1] == {
            "filter": "bottom",
            "limit": 117,
            "start": 23,
        }


def test_db_stats(run_cli):
    args = ["--apiurl", "http://example.com/yourls-api.php", "db-stats"]

    db_stats = DBStats(total_links=200, total_clicks=5000)

    patch_db_stats = patch(
        "yourls.core.YOURLSAPIMixin.db_stats", autospec=True, return_value=db_stats
    )

    with patch_db_stats as mock_db_stats:
        result = run_cli(args)
        assert result.exit_code == 0
        expected = format_dbstats(db_stats) + "\n"
        assert result.stdout == expected
        assert mock_db_stats.call_count == 1


def test_connection_error(run_cli):
    """If Requests can't connect, the first argument of its exception is a
    urllib3 exception instead of a string.
    """
    args = ["--apiurl", "http://example.com/yourls-api.php", "db-stats"]

    error = requests.ConnectionError(
        MaxRetryError(HTTPConnectionPool("example.com"), "/yourls-api.php")
    )

    patch_db_stats = patch(
        "yourls.core.YOURLSAPIMixin.db_stats", autospec=True, side_effect=[error]
    )

    with patch_db_stats:
        result = run_cli(args)
        assert result.exit_code == 1
        assert result.stderr == f"Error: {error}\n"


def test_timed_signature(run_cli):
    args = [
        "--apiurl",
        "http://example.com/yourls-api.php",
        "--signature",
        "abcdefghij",
        "--timed-signature",
        "db-stats",
    ]

    patch_client = patch("yourls.__main__.YOURLSClient", autospec=True)

    with patch_client as mock_client:
        result = run_cli(args)
        assert result.exit_code == 0
        mock_client.assert_called_once_with(
            apiurl="http://example.com/yourls-api.php",
            signature="abcdefghij",
            username=None,
            password=None,
            timed_signature=True,
        )
