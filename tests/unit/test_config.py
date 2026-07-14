"""Unit tests for the example config + to_text round-trip."""

from __future__ import annotations

from postgrest_py.config import example_config_file, read_app_config, to_text


def test_example_config_file_starts_with_admin_comment() -> None:
    assert example_config_file().startswith(
        "## Admin server used for checks. It's disabled by default"
    )


def test_example_config_file_ends_with_legacy_target_names() -> None:
    text = example_config_file()
    assert text.rstrip().endswith("url-use-legacy-target-names = true")


def test_to_text_has_canonical_top_key() -> None:
    # First key in Config.toText is ``client-error-verbosity``.
    conf = read_app_config()
    assert to_text(conf).splitlines()[0].startswith("client-error-verbosity =")