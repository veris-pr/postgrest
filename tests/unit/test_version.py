"""Unit tests for the version helpers — port of ``Version.hs`` doctests."""

from __future__ import annotations

from postgrest_py.version import docs_version, pretty_version


def test_pretty_version_is_pre_release_for_single_component() -> None:
    # cabal ``version: 15`` → single component → pre-release.
    assert pretty_version() == "15 (pre-release)"


def test_docs_version_links_to_latest_for_pre_release() -> None:
    assert docs_version() == "latest"