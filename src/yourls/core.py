import hashlib
import time

import requests

from .data import DBStats, _json_to_shortened_url, _validate_yourls_response
from .exceptions import YOURLSHTTPError


def _create_timed_signature(signature):
    """Return the parameters for a signature that expires."""
    timestamp = str(int(time.time()))
    return {
        "signature": hashlib.sha256(f"{timestamp}{signature}".encode()).hexdigest(),
        "timestamp": timestamp,
        # YOURLS before 1.10.5 assumes MD5 if "hash" is omitted; 1.10.5 and
        # later reject MD5 by default.
        "hash": "sha256",
    }


class YOURLSClientBase:
    """Base class for YOURLS client that provides initialiser and api request method."""

    def __init__(
        self,
        apiurl,
        username=None,
        password=None,
        signature=None,
        *,
        timed_signature=False,
    ):
        self.apiurl = apiurl
        if username and password and signature is None:
            self._data = {"username": username, "password": password}
        elif username is None and password is None and signature:
            self._data = {"signature": signature}
        elif username is None and password is None and signature is None:
            self._data = {}
        else:
            raise TypeError(
                "If server requires authentication, either pass username and "
                "password or signature. Otherwise, leave set to default (None)"
            )

        if timed_signature and signature is None:
            raise TypeError("timed_signature requires signature")

        self._timed_signature = timed_signature
        self._data["format"] = "json"

    def _api_request(self, params):
        params = params.copy()
        params.update(self._data)

        if self._timed_signature:
            params.update(_create_timed_signature(self._data["signature"]))

        # Error messages can include the URL, so it mustn't contain credentials.
        response = requests.post(self.apiurl, data=params, allow_redirects=False)

        # Following a 301 or 302 would change the request to GET and drop the
        # parameters. Following a 307 or 308 could send the credentials to
        # another server.
        if response.is_redirect:
            location = response.headers["Location"]
            raise YOURLSHTTPError(
                f"{self.apiurl} redirects to {location}. Check the API URL.",
                response=response,
            )

        jsondata = _validate_yourls_response(response, params)
        return jsondata


class YOURLSAPIMixin:
    """Mixin to provide default YOURLS API methods."""

    def shorten(self, url, keyword=None, title=None):
        """Shorten URL with optional keyword and title.

        Parameters:
            url: URL to shorten.
            keyword: Optionally choose keyword for short URL, otherwise automatic.
            title: Optionally choose title, otherwise taken from web page.

        Returns:
            ShortenedURL: Shortened URL and associated data.

        Raises:
            ~yourls.exceptions.YOURLSKeywordExistsError: The passed keyword
                already exists. This exception has a ``keyword`` attribute.

            ~yourls.exceptions.YOURLSURLExistsError: The URL has already been
                shortened. This exception has a ``url`` attribute, which is an
                instance of :py:class:`~yourls.data.ShortenedURL` for the
                existing short URL.

            ~yourls.exceptions.YOURLSNoURLError: URL missing.

            ~yourls.exceptions.YOURLSNoLoopError: Cannot shorten a shortened URL.

            ~yourls.exceptions.YOURLSAPIError: Unhandled API error.

            ~yourls.exceptions.YOURLSHTTPError: HTTP error with response from
                YOURLS API.

            requests.exceptions.HTTPError: Generic HTTP error.
        """
        data = {"action": "shorturl", "url": url, "keyword": keyword, "title": title}
        jsondata = self._api_request(params=data)

        url = _json_to_shortened_url(jsondata["url"], jsondata["shorturl"])

        return url

    def expand(self, short):
        """Expand short URL or keyword to long URL.

        Parameters:
            short: Short URL (``http://example.com/abc``) or keyword (abc).

        :return: Expanded/long URL, e.g.
                 ``https://www.youtube.com/watch?v=dQw4w9WgXcQ``

        Raises:
            ~yourls.exceptions.YOURLSHTTPError: HTTP error with response from
                YOURLS API.
            requests.exceptions.HTTPError: Generic HTTP error.
        """
        data = {"action": "expand", "shorturl": short}
        jsondata = self._api_request(params=data)

        return jsondata["longurl"]

    def url_stats(self, short):
        """Get stats for short URL or keyword.

        Parameters:
            short: Short URL (http://example.com/abc) or keyword (abc).

        Returns:
            ShortenedURL: Shortened URL and associated data.

        Raises:
            ~yourls.exceptions.YOURLSHTTPError: HTTP error with response from
                YOURLS API.
            requests.exceptions.HTTPError: Generic HTTP error.
        """
        data = {"action": "url-stats", "shorturl": short}
        jsondata = self._api_request(params=data)

        return _json_to_shortened_url(jsondata["link"])

    def stats(self, filter, limit, start=None):
        """Get stats about links.

        Parameters:
            filter: 'top', 'bottom', 'rand', or 'last'.
            limit: Number of links to return from filter.
            start: Optional start number.

        Returns:
            Tuple containing list of ShortenedURLs and DBStats.

        Example:

            .. code-block:: python

                links, stats = yourls.stats(filter='top', limit=10)

        Raises:
            ValueError: Incorrect value for filter parameter.
            requests.exceptions.HTTPError: Generic HTTP Error
        """
        # Normalise random to rand, even though it's accepted by API.
        if filter == "random":
            filter = "rand"

        valid_filters = ("top", "bottom", "rand", "last")
        if filter not in valid_filters:
            msg = "filter must be one of {}".format(", ".join(valid_filters))
            raise ValueError(msg)

        data = {"action": "stats", "filter": filter, "limit": limit, "start": start}
        jsondata = self._api_request(params=data)

        stats = DBStats(
            total_clicks=int(jsondata["stats"]["total_clicks"]),
            total_links=int(jsondata["stats"]["total_links"]),
        )

        links = []

        if "links" in jsondata:
            # There can be fewer links than the limit.
            for i in range(1, len(jsondata["links"]) + 1):
                key = f"link_{i}"
                links.append(_json_to_shortened_url(jsondata["links"][key]))

        return links, stats

    def db_stats(self):
        """Get database statistics.

        Returns:
            DBStats: Total clicks and links statistics.

        Raises:
            requests.exceptions.HTTPError: Generic HTTP Error
        """
        data = {"action": "db-stats"}
        jsondata = self._api_request(params=data)

        stats = DBStats(
            total_clicks=int(jsondata["db-stats"]["total_clicks"]),
            total_links=int(jsondata["db-stats"]["total_links"]),
        )

        return stats


class YOURLSClient(YOURLSAPIMixin, YOURLSClientBase):
    """YOURLS client."""
