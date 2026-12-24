import pytest

from yourls.__main__ import cli


@pytest.fixture(scope="module")
def set_defaults():
    """We load the option defaults from config files; reset the defaults here
    so we can test.
    """
    for param in cli.params:
        param.default = None
