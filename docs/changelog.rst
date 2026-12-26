**********
Change Log
**********

.. towncrier-draft-entries::

   Unreleased

.. towncrier release notes start

`1.3.1 <https://github.com/RazerM/yourls-python/releases/tag/1.3.1>`_ - 2026-12-26
----------------------------------------------------------------------------------

Fixed
~~~~~

- Help for a command, such as ``yourls shorten --help``, no longer needs an API URL. (`#22 <https://github.com/RazerM/yourls-python/issues/22>`_)


`1.3.0 <https://github.com/RazerM/yourls-python/releases/tag/1.3.0>`_ - 2026-12-26
----------------------------------------------------------------------------------

Added
~~~~~

- Support for :ref:`timed signatures <timed-signatures>`, which let you send a signature that expires instead of your normal one. (`#4 <https://github.com/RazerM/yourls-python/issues/4>`_)
- Support for Python 3.11 to 3.15. (`#10 <https://github.com/RazerM/yourls-python/issues/10>`_)


Changed
~~~~~~~

- An API URL that redirects now raises :class:`~yourls.exceptions.YOURLSHTTPError` instead of following the redirect.
  If your server redirects ``http://`` to ``https://``, use the ``https://`` URL. (`#17 <https://github.com/RazerM/yourls-python/issues/17>`_)


Removed
~~~~~~~

- Support for Python 3.10 and older, including Python 2.7. (`#10 <https://github.com/RazerM/yourls-python/issues/10>`_)
- ``yourls.__version__``, ``__author__``, ``__license__`` and ``__description__``.
  Use :mod:`importlib.metadata` instead. (`#10 <https://github.com/RazerM/yourls-python/issues/10>`_)


Fixed
~~~~~

- A response that isn't JSON now raises :class:`~yourls.exceptions.YOURLSHTTPError` with a message to check the API URL. (`#3 <https://github.com/RazerM/yourls-python/issues/3>`_)
- Fixed a :class:`KeyError` in :meth:`~yourls.core.YOURLSAPIMixin.stats` when the server has fewer links than the limit. (`#6 <https://github.com/RazerM/yourls-python/issues/6>`_)
- Fixed a crash in the :doc:`command line interface <cli>` when it can't reach the server.
  It now shows the connection error. (`#14 <https://github.com/RazerM/yourls-python/issues/14>`_)
- With YOURLS 1.9 and later, :meth:`~yourls.core.YOURLSAPIMixin.shorten` raises :class:`~yourls.exceptions.YOURLSURLExistsError` and :class:`~yourls.exceptions.YOURLSKeywordExistsError` again, instead of :class:`~yourls.exceptions.YOURLSHTTPError`.
  The ``yourls shorten`` command shows the existing short URL again. (`#15 <https://github.com/RazerM/yourls-python/issues/15>`_)


Security
~~~~~~~~

- Error messages that include the request URL no longer show your YOURLS signature or password.
  The client now sends them in the body of a ``POST`` request instead. (`#17 <https://github.com/RazerM/yourls-python/issues/17>`_)


1.2.3_
------

Fixed
~~~~~

- ``yourls`` can be installed with setuptools v38.0+, which requires
  ``install_requires`` in ``setup.py`` to be ordered.

1.2.2_ - 2016-01-29
-------------------

Fixed
~~~~~

- Exceptions used incorrect ``super()`` calls.
- Conditional dependencies now work with wheel format.

1.2.1_ - 2015-11-24
-------------------

Fixed
~~~~~

- Unicode handling on Python 2 in CLI.

1.2.0_ - 2015-11-16
-------------------

Changed
~~~~~~~

- Nicer CLI output for ``ShortenedURL`` and ``DBStats`` objects.

Fixed
~~~~~

- ``NoSectionError`` with blank configuration file (`#2`_)
- Short option for ``--start`` when calling ``yourls stats`` changed to ``-b`` to prevent conflict with ``-s`` for ``--simple`` (`#1`_).

1.1.1_ - 2015-11-15
-------------------

Fixed
~~~~~

- Fixed CLI on Python 2 due to incorrect use of ``ConfigParser``.
- Incorrect ``ConfigParser`` import.

1.1.0_ - 2015-11-15
-------------------

Added
~~~~~

- :doc:`Command line interface <cli>`.
- Documentation section on exception handling.

Changed
~~~~~~~

- Rename ``yourls.api`` sub-module to ``yourls.data``.
- Rename ``yourls.exc`` sub-module to ``yourls.exceptions``. Users should be importing directly from ``yourls`` anyway.

1.0.1_ - 2015-11-01
-------------------

Added
~~~~~

- Added usage page to documentation.

Changed
~~~~~~~

- Split ``YOURLSClient`` class into ``YOURLSClientBase`` and ``YOURLSAPIMixin`` to make it easier to re-use.
- Refactored the code for clarity.

1.0.0_ - 2015-11-01
-------------------

First release.

.. _1.2.3: https://github.com/RazerM/yourls-python/compare/1.2.2...1.2.3
.. _1.2.2: https://github.com/RazerM/yourls-python/compare/1.2.1...1.2.2
.. _1.2.1: https://github.com/RazerM/yourls-python/compare/1.2.0...1.2.1
.. _1.2.0: https://github.com/RazerM/yourls-python/compare/1.1.1...1.2.0
.. _1.1.1: https://github.com/RazerM/yourls-python/compare/1.1.0...1.1.1
.. _1.1.0: https://github.com/RazerM/yourls-python/compare/1.0.1...1.1.0
.. _1.0.1: https://github.com/RazerM/yourls-python/compare/1.0.0...1.0.1
.. _1.0.0: https://github.com/RazerM/yourls-python/compare/01e4bf7b77738eaca1246e238266887e009e0dbb...1.0.0
.. _#1: https://github.com/RazerM/yourls-python/issues/1
.. _#2: https://github.com/RazerM/yourls-python/issues/2
