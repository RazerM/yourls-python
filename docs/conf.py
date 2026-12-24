"""Configuration file for the Sphinx documentation builder.

This file only contains a selection of the most common options. For a full
list see the documentation:
https://www.sphinx-doc.org/en/master/usage/configuration.html
"""

import re
from importlib.metadata import distribution
from pathlib import Path

# -- Project information -----------------------------------------------------

dist = distribution("yourls")

author_email = dist.metadata["Author-email"]
author, _ = re.match(r"(.*) <(.*)>", author_email).groups()

project = "yourls"
copyright = f"2015, {author}"

release = dist.version
version = release

html_title = f"{project} {release}"


# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinxcontrib.towncrier.ext",
]

# Render pending newsfragments at the top of the change log, so that previews
# built from pull requests show their entries.
towncrier_draft_include_empty = False
towncrier_draft_working_directory = str(Path(__file__).resolve().parent.parent)

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]


# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.
#
html_theme = "furo"

# -- Extension configuration -------------------------------------------------

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "logbook": ("https://logbook.readthedocs.io/en/stable", None),
    "requests": ("https://requests.readthedocs.io/en/latest", None),
}

autodoc_member_order = "bysource"

napoleon_numpy_docstring = False
