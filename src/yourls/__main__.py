import os.path
import shutil
import textwrap
from configparser import ConfigParser, NoOptionError, NoSectionError
from contextlib import contextmanager
from dataclasses import dataclass
from functools import cached_property

import click
import requests

from yourls import YOURLSAPIError, YOURLSClient, YOURLSURLExistsError

"""yourls

Usage:
  yourls shorten <url> [--keyword <keyword> --title <title>]
  yourls expand <shorturl>
  yourls url-stats <shorturl>
  yourls stats <filter> <limit> [--start <start>]
  yourls db-stats

Options:
  -k <keyword>, --keyword <keyword>
  -t <title>, --title <title>
  -s <start>, --start <start>  Filter start number
"""

config = ConfigParser()
config_paths = [".yourls", os.path.expanduser("~/.yourls")]
config.read(config_paths)


def config_value(name):
    """Return callable that returns config value if it exists."""

    def get():
        try:
            return config.get("yourls", name)
        except (NoOptionError, NoSectionError):
            return None

    return get


@contextmanager
def catch_exceptions():
    try:
        yield
    except (YOURLSAPIError, requests.RequestException) as exc:
        # Prevent duplicate "Error: ", because Click adds it too.
        error_msg = str(exc).replace("Error: ", "")
        raise click.ClickException(error_msg)


def format_shorturl(shorturl):
    title = shorturl.title.replace('"', r"\"")

    fstring = textwrap.dedent("""
    {s.shorturl}
      url:    {url}
      title:  {title}
      date:   {s.date!s}
      IP:     {s.ip}
      clicks: {s.clicks}
    """).strip()

    terminal_size = shutil.get_terminal_size(fallback=(80, 20))

    indent = len("  clicks: ")  # longest row
    width = terminal_size.columns - indent
    textwrapper = textwrap.TextWrapper(
        width=width, initial_indent="", subsequent_indent=" " * indent
    )
    url = textwrapper.fill(shorturl.url)
    title = textwrapper.fill(shorturl.title)

    return fstring.format(s=shorturl, url=url, title=title)


def format_dbstats(dbstats):
    fstring = "{s.total_clicks} total clicks, {s.total_links} total links"
    return fstring.format(s=dbstats)


@dataclass
class CliEnv:
    """State shared by the CLI commands."""

    apiurl: str | None
    signature: str | None
    username: str | None
    password: str | None
    timed_signature: bool | None

    @cached_property
    def client(self):
        """Create the client when a command first uses it, because showing a
        command's help doesn't need any configuration.
        """
        if self.apiurl is None:
            raise click.UsageError("apiurl missing. See 'yourls --help'")

        if self.timed_signature and self.signature is None:
            raise click.UsageError(
                "timed signatures require a signature. See 'yourls --help'"
            )

        try:
            return YOURLSClient(
                apiurl=self.apiurl,
                signature=self.signature,
                username=self.username,
                password=self.password,
                timed_signature=self.timed_signature,
            )
        except TypeError:
            raise click.UsageError(
                "authentication paremeters overspecified. See 'yourls --help'"
            )


pass_cli_env = click.make_pass_decorator(CliEnv)


@click.group()
@click.option("--apiurl", default=config_value("apiurl"))
@click.option("--signature", default=config_value("signature"))
@click.option("--username", default=config_value("username"))
@click.option("--password", default=config_value("password"))
@click.option(
    "--timed-signature/--no-timed-signature",
    default=config_value("timed_signature"),
    help="Send an expiring signature instead of your normal one.",
)
@click.pass_context
def cli(ctx, apiurl, signature, username, password, timed_signature):
    """Command line interface for YOURLS.

    Configuration parameters can be passed as switches or stored in .yourls or
    ~/.yourls.

    If your YOURLS server requires authentication, please provide one of the
    following:

    \b
    • apiurl and signature
    • apiurl, username, and password

    Configuration file format:

    \b
    [yourls]
    apiurl = https://example.com/yourls-api.php
    signature = abcdefghij
    """
    ctx.obj = CliEnv(
        apiurl=apiurl,
        signature=signature,
        username=username,
        password=password,
        timed_signature=timed_signature,
    )


@cli.command()
@click.argument("url")
@click.option("--keyword", "-k")
@click.option("--title", "-t")
@click.option(
    "--only-new/--allow-existing",
    default=False,
    help="Exit with error if URL has already been shortened. (Default: allow existing)",
)
@click.option(
    "--simple",
    "-s",
    is_flag=True,
    help="Print short URL instead of full ShortenedURL object",
)
@pass_cli_env
def shorten(cli_env, url, keyword, title, only_new, simple):
    new = True
    try:
        shorturl = cli_env.client.shorten(url, keyword=keyword, title=title)
    except YOURLSURLExistsError as exc:
        shorturl = exc.url
        new = False
        if only_new:
            raise click.ClickException(exc.args[0])
    except (YOURLSAPIError, requests.RequestException) as exc:
        raise click.ClickException(exc.args[0])

    if simple:
        linkstr = shorturl.shorturl
    else:
        linkstr = format_shorturl(shorturl)

    if only_new:
        status = ""
    else:
        status = "New: " if new else "Exists: "

    click.echo(f"{status}{linkstr}")


@cli.command()
@click.argument("shorturl")
@pass_cli_env
def expand(cli_env, shorturl):
    with catch_exceptions():
        longurl = cli_env.client.expand(shorturl)
    click.echo(longurl)


@cli.command("url-stats")
@click.argument("shorturl")
@pass_cli_env
def url_stats(cli_env, shorturl):
    with catch_exceptions():
        shorturl = cli_env.client.url_stats(shorturl)

    linkstr = format_shorturl(shorturl)
    click.echo(linkstr)


@cli.command(help="Filter links by 'top', 'bottom', 'rand', or 'last'")
@click.argument("filter", type=click.Choice(("top", "bottom", "rand", "last")))
@click.argument("limit", type=int)
@click.option("--start", "-b", type=int)
@click.option(
    "--simple",
    "-s",
    is_flag=True,
    help="Print short URLs instead of full ShortenedURL objects",
)
@pass_cli_env
def stats(cli_env, filter, limit, start, simple):
    with catch_exceptions():
        links, stats = cli_env.client.stats(filter=filter, limit=limit, start=start)
    click.echo(format_dbstats(stats))
    for link in links:
        if simple:
            linkstr = link.shorturl
        else:
            linkstr = format_shorturl(link)
        click.echo(linkstr)


@cli.command("db-stats")
@pass_cli_env
def db_stats(cli_env):
    with catch_exceptions():
        stats = cli_env.client.db_stats()
    click.echo(format_dbstats(stats))


if __name__ == "__main__":
    cli(prog_name="yourls")
