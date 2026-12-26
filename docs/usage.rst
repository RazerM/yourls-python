*****
Usage
*****

Installation
------------

.. code:: bash

    $ pip install yourls

Overview
--------

yourls is a Python client for your `YOURLS`_ server. The API is fairly simple,
and API errors are turned into Python exceptions.

.. _`YOURLS`: https://yourls.org

The main functionality is shown here:

.. code:: python

    >>> from yourls import YOURLSClient

    >>> yourls = YOURLSClient('https://example.com/yourls-api.php', signature='6f344c2a8p')
    >>> shorturl = yourls.shorten('http://google.com')
    >>> shorturl
    ShortenedURL(
        shorturl='https://example.com/abcde',
        url='http://google.com',
        title='Google',
        date=datetime.datetime(2015, 10, 31, 14, 31, 4),
        ip='203.0.113.0',
        clicks=0,
        keyword='abcde')

    >>> yourls.expand('abcde')
    'http://google.com'
    >>> yourls.expand('https://example.com/abcde')
    'http://google.com'

    >>> yourls.url_stats('abcde')
    ShortenedURL(
        shorturl='https://example.com/abcde',
        url='http://google.com',
        title='Google',
        date=datetime.datetime(2015, 10, 31, 14, 31, 4),
        ip='203.0.113.0',
        clicks=0,
        keyword='abcde')

    >>> links, stats = yourls.stats(filter='random', limit=2)
    >>> links
    [ShortenedURL(
        shorturl='https://example.com/abcde',
        url='http://google.com',
        title='Google',
        date=datetime.datetime(2015, 10, 31, 14, 31, 4),
        ip='203.0.113.0',
        clicks=2,
        keyword='abcde'),
    ShortenedURL(
        shorturl='https://example.com/gd65t',
        url='http://www.youtube.com',
        title='YouTube',
        date=datetime.datetime(2015, 10, 31, 11, 34, 5),
        ip='203.0.113.0',
        clicks=567,
        keyword='gd65t')]
    >>> stats
    DBStats(total_clicks=1234, total_links=5678)

    >>> yourls.db_stats()
    DBStats(total_clicks=1234, total_links=5678)

.. _exception-handling:

Exception Handling
------------------

The :py:class:`YOURLSClient` methods can raise several exceptions. With the
exception of :py:class:`~yourls.exceptions.YOURLSURLExistsError` and
:py:class:`~yourls.exceptions.YOURLSKeywordExistsError`, they all inherit from
:py:class:`requests.HTTPError`, so it's not necessary to catch all the
exceptions individually if you just want to display the error to the user:

.. code-block:: python

    try:
        shorturl = yourls.shorten(url, keyword=keyword)
    except YOURLSURLExistsError as exc:
        shorturl = exc.url
    except YOURLSKeywordExistsError as exc:
        print("Keyword '{}' already exists.".format(exc.keyword))
    except requests.HTTPError as exc:
        print(exc.args[0])

.. seealso::

    Requests itself can raise more exceptions, so you might want to catch
    :class:`requests.exceptions.RequestException`.

    `Errors and Exceptions: <https://requests.readthedocs.io/en/latest/user/quickstart/#errors-and-exceptions>`_
        In the event of a network problem (e.g. DNS failure, refused connection,
        etc), Requests will raise a :class:`~requests.exceptions.ConnectionError`
        exception.

        In the rare event of an invalid HTTP response, Requests will raise an
        :class:`~requests.exceptions.HTTPError` exception.

        If a request times out, a :class:`~requests.exceptions.Timeout` exception
        is raised.

        All exceptions that Requests explicitly raises inherit from
        :class:`requests.exceptions.RequestException`.

Logging
-------

Logging is disabled by default. Let's enable the logger and set up a logbook
handler.

.. code-block:: python

    from logbook import StderrHandler
    from yourls import YOURLSClient, logger

    logger.disabled = False

    yourls = YOURLSClient('https://example.com/yourls-api.php', signature='6f344c2a8p')

    with StderrHandler():
        yourls.shorten('http://www.google.com')

Here, `logger` is an instance of :py:class:`logbook.Logger`. By default, the
level is set to :py:data:`logbook.NOTSET` (i.e. everything is logged).

In our example, we would see the following output:

.. code::

    [2015-11-01 17:15:57.899368] DEBUG: yourls: Received <Response [200]> with JSON {'message': 'http://www.google.com added to database', 'url': {'keyword': 'abcde', 'title': 'Google', 'date': '2015-11-01 17:15:57', 'url': 'http://www.google.com', 'ip': '203.0.113.0'}, 'status': 'success', 'shorturl': 'https://example.com/abcde', 'title': 'Google', 'statusCode': 200}

.. _timed-signatures:

Timed Signatures
----------------

Your signature is a secret token for the YOURLS API, which you can find on the
Tools page of your YOURLS server. The client sends it with every request, and it
works until the server's ``YOURLS_COOKIEKEY`` setting is changed.

If someone else might see your requests, use a `timed signature`_ instead. The
client still needs your signature, but doesn't send it. Each request has a new
signature that expires after 12 hours, unless your server has a different
``YOURLS_NONCE_LIFE`` setting.

.. code-block:: python

    yourls = YOURLSClient(
        'https://example.com/yourls-api.php',
        signature='6f344c2a8p',
        timed_signature=True,
    )

On the :doc:`command line <cli>`, use ``--timed-signature``, or add
``timed_signature = true`` to the configuration file.

This needs YOURLS 1.7.7 or later, and doesn't work with a username and password.

.. _`timed signature`: https://yourls.org/docs/guide/advanced/passwordless-api

API Plugins
-----------

If you want to support YOURLS plugins that add API methods
(e.g. `API Delete`_), the following is the recommended way to do so.

.. code-block:: python

    from yourls import YOURLSClientBase, YOURLSAPIMixin

    class YOURLSDeleteMixin:
        def delete(self, short):
            data = dict(action='delete', shorturl=short)
            self._api_request(params=data)

    class YOURLSClient(YOURLSDeleteMixin, YOURLSAPIMixin, YOURLSClientBase):
        """YOURLS client with API delete support."""

.. _`API Delete`: https://github.com/claytondaley/yourls-api-delete
