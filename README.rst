yourls
------

|PyPI| |Documentation| |Test coverage| |MIT License|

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

.. |PyPI| image:: https://img.shields.io/pypi/v/yourls.svg
   :target: https://pypi.org/project/yourls/
.. |Documentation| image:: https://img.shields.io/badge/docs-read%20now-blue.svg
   :target: https://yourls-python.readthedocs.io/en/stable/
.. |Test coverage| image:: https://codecov.io/gh/RazerM/yourls-python/graph/badge.svg
   :target: https://codecov.io/gh/RazerM/yourls-python
.. |MIT License| image:: https://img.shields.io/pypi/l/yourls.svg
   :target: https://raw.githubusercontent.com/RazerM/yourls-python/main/LICENSE.txt
