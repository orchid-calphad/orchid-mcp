"""The pre-restyle public names of the package keep working."""

from __future__ import annotations

from unittest import TestCase

import pytest

from orchid_mcp import chem, datasource, report, server, stdio, tools
from orchid_mcp.datasource import DataSource

old_names = {
    chem: ("ELEMENTS",),
    datasource: ("DEFAULT_DATA_URL", "DEFAULT_SITE_DATA_URL", "USER_AGENT"),
    report: ("ISSUE_URL", "REPORT_NOTE", "TEMPLATE", "VALUE_MAX"),
    server: ("INSTRUCTIONS", "PROTOCOL_VERSION", "RESOURCES", "SERVER_NAME", "TOOLS", "handle_request", "run_fallback_stdio"),
    tools: (
        "BIB_CITE_TEXT",
        "BIB_DIRECTIONS",
        "BIB_RELATIONS",
        "BIB_ROLES",
        "BIB_USED_MAX",
        "CITE_TEXT",
        "ChemError",
        "DFT_LAYERS",
        "DataSource",
        "DataSourceError",
        "EVIDENCE_CLASSES",
        "FIELDS",
        "FIELDS_NOTE",
        "KJ_PER_MOL_PER_EV",
        "NotFound",
        "N_FOLDS",
        "PHASE_TIERS",
        "PUBLIC_DATA_URL",
        "QUOTE_MAX",
        "REPORT_NOTE",
        "SITE_URL",
        "TDB_STATEMENT_MAX",
        "element",
        "system_id",
    ),
}


class _FakeServer:
    """Stand-in for an SDK server that records how it was run."""

    def __init__(self, cfg: dict | None) -> None:
        """Keep the address configured at build time, when there is one."""
        if cfg is not None:
            self._orchid_http = cfg
        self.kwargs: dict = {}

    def run(self, **kwargs) -> None:
        """Record the run arguments."""
        self.kwargs = kwargs


class TestOldNames(TestCase):
    """Old module constants, functions and methods are still importable."""

    def test_every_old_name_exists(self):
        """Each old name is an attribute of the module that used to define it."""
        for module, names in old_names.items():
            for name in names:
                self.assertTrue(hasattr(module, name), f"{module.__name__}.{name}")

    def test_old_server_names_are_the_current_objects(self):
        """The old server constants and the names moved to stdio are the current objects."""
        self.assertIs(server.TOOLS, server.tool_functions)
        self.assertIs(server.handle_request, stdio.handle_request)
        self.assertEqual(server.PROTOCOL_VERSION, stdio.protocol_version)

    def test_unknown_server_attribute_raises(self):
        """An attribute that never existed still raises AttributeError."""
        with pytest.raises(AttributeError):
            _ = server.no_such_name

    def test_public_url_replaces_the_base(self):
        """DataSource.public_url joins the cleaned path to base_url, or to public_base when given."""
        ds = DataSource(base_url="https://example.invalid/data")
        self.assertEqual(ds.public_url("a/b.json"), "https://example.invalid/data/a/b.json")
        self.assertEqual(ds.public_url("a/b.json", "https://pub.invalid"), "https://pub.invalid/a/b.json")


class TestRunSdkAddress(TestCase):
    """run_sdk uses the address configured through build_fastmcp unless given another one."""

    def test_two_arguments_keep_the_configured_address(self):
        """run_sdk(server, 'http') binds to the host and port the server was built with."""
        fake = _FakeServer({"host": "0.0.0.0", "port": 9000, "gen": 2})
        server.run_sdk(fake, "http")
        self.assertEqual(fake.kwargs, {"transport": "streamable-http", "host": "0.0.0.0", "port": 9000})

    def test_explicit_address_wins(self):
        """A host and port passed to run_sdk override the configured ones."""
        fake = _FakeServer({"host": "0.0.0.0", "port": 9000, "gen": 2})
        server.run_sdk(fake, "http", "127.0.0.1", 9100)
        self.assertEqual(fake.kwargs, {"transport": "streamable-http", "host": "127.0.0.1", "port": 9100})

    def test_first_generation_sdk_takes_the_address_at_build_time(self):
        """For the 1.x SDK the address is already in the server, so run gets no host or port."""
        fake = _FakeServer({"host": "0.0.0.0", "port": 9000, "gen": 1})
        server.run_sdk(fake, "http")
        self.assertEqual(fake.kwargs, {"transport": "streamable-http"})

    def test_stdio_ignores_the_address(self):
        """The stdio transport runs without host or port."""
        fake = _FakeServer({"host": "0.0.0.0", "port": 9000, "gen": 2})
        server.run_sdk(fake, "stdio")
        self.assertEqual(fake.kwargs, {"transport": "stdio"})
