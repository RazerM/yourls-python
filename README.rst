yourls
------

|PyPI Version| |Documentation| |CI Status| |Coverage| |Python Version| |MIT License|

Installation
~~~~~~~~~~~~

.. code:: bash

    $ pip install yourls

Example
~~~~~~~

.. code:: python

   >>> from yourls import YOURLSClient

   >>> yourls = YOURLSClient('https://example.com/yourls-api.php', signature='6f344c2a8p')
   >>> yourls.shorten('http://google.com')
   ShortenedURL(
       shorturl='https://example.com/abcde',
       url='http://google.com',
       title='Google',
       date=datetime.datetime(2015, 10, 31, 14, 31, 4),
       ip='203.0.113.0',
       clicks=0,
       keyword='abcde')

Documentation
~~~~~~~~~~~~~

For in-depth information, `visit the
documentation <https://yourls-python.readthedocs.io/en/latest/>`__!

.. |CI Status| image:: https://github.com/RazerM/yourls-python/actions/workflows/ci.yml/badge.svg?branch=master
   :target: https://github.com/RazerM/yourls-python/actions/workflows/ci.yml
.. |PyPI Version| image:: https://img.shields.io/pypi/v/yourls.svg?style=flat-square
   :target: https://pypi.org/project/yourls/
.. |Python Version| image:: https://img.shields.io/pypi/pyversions/yourls.svg?style=flat-square
   :target: https://pypi.org/project/yourls/
.. |MIT License| image:: https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square
   :target: https://raw.githubusercontent.com/RazerM/yourls-python/master/LICENSE.txt
.. |Coverage| image:: https://codecov.io/gh/RazerM/yourls-python/branch/master/graph/badge.svg
   :target: https://codecov.io/gh/RazerM/yourls-python
.. |Documentation| image:: https://img.shields.io/badge/docs-latest-brightgreen.svg?style=flat-square
   :target: https://yourls-python.readthedocs.io/en/latest/
