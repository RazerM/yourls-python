import pytest
from click.testing import CliRunner

from yourls.__main__ import cli


@pytest.fixture(scope="module")
def set_defaults():
    """We load the option defaults from config files; reset the defaults here
    so we can test.
    """
    for param in cli.params:
        param.default = None


@pytest.fixture
def cli_runner():
    return CliRunner()


@pytest.fixture
def run_cli(cli_runner, set_defaults):
    def invoke(args, *, cli=cli, catch_exceptions=False, **kwargs):
        """A wrapper of cli_runner.invoke that allows cli to be overwritten,
        since it comes before args.
        """
        return cli_runner.invoke(cli, args, catch_exceptions=catch_exceptions, **kwargs)

    return invoke
