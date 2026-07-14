"""CLI — port of ``src/PostgREST/CLI.hs``.

Mirrors the optparse-applicative layout:
  - positional ``FILENAME`` (optional config path)
  - ``--dump-config`` / ``--dump-schema`` / ``--ready`` (mutually exclusive,
    default = ``run``; precedence: dump-config > dump-schema > ready > run)
  - ``--version`` / ``-v`` and ``--example`` / ``-e`` short-circuit and exit
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from typing import Sequence

from .version import pretty_version


@dataclass(frozen=True)
class CLI:
    """Parsed CLI options — port of ``CLI`` record in ``CLI.hs``."""

    command: str  # "run" | "dump-config" | "dump-schema" | "ready"
    path: str | None  # ``cliPath :: Maybe FilePath``


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="postgrest",
        description=(
            f"PostgREST {pretty_version()} / "
            "create a REST API to an existing Postgres database"
        ),
        add_help=True,
    )
    parser.add_argument(
        "-v", "--version", action="store_true", help="Show the version information"
    )
    parser.add_argument(
        "-e", "--example", action="store_true", help="Show an example configuration file"
    )
    parser.add_argument(
        "--dump-config", action="store_true", help="Dump loaded configuration and exit"
    )
    parser.add_argument(
        "--dump-schema",
        action="store_true",
        help=(
            "Dump loaded schema as JSON and exit "
            "(for debugging, output structure is unstable)"
        ),
    )
    parser.add_argument(
        "--ready",
        action="store_true",
        help=(
            "Checks the health of PostgREST by doing a request on the "
            "admin server /ready endpoint"
        ),
    )
    parser.add_argument(
        "filename",
        nargs="?",
        metavar="FILENAME",
        help="Path to configuration file",
    )
    return parser


def read_cli_show_help(argv: Sequence[str] | None = None) -> CLI:
    """Parse CLI args, handling ``--version``/``--example`` short-circuits.

    Port of ``readCLIShowHelp`` in ``CLI.hs``.
    """
    args = _build_parser().parse_args(argv)

    if args.version:
        print(f"PostgREST {pretty_version()}")
        sys.exit(0)
    if args.example:
        # Imported lazily so --version/--example stay lightweight.
        from .config import example_config_file

        sys.stdout.write(example_config_file())
        sys.exit(0)

    # Precedence mirrors the ``<|>`` alternation in ``cliParser``.
    if args.dump_config:
        command = "dump-config"
    elif args.dump_schema:
        command = "dump-schema"
    elif args.ready:
        command = "ready"
    else:
        command = "run"

    return CLI(command=command, path=args.filename)


def main(argv: Sequence[str] | None = None) -> None:
    """Program entry — port of ``CLI.main``."""
    cli = read_cli_show_help(argv)

    # Imported lazily so ``--version``/``--example`` work without a DB/config.
    from .config import ConfigError, read_app_config, to_text

    try:
        conf = read_app_config(path=cli.path)
    except ConfigError as exc:
        sys.stderr.write(f"{exc}\n")
        raise SystemExit(1)

    if cli.command == "ready":
        from .client import ready

        ready(conf)
        return

    from . import app_state

    state = app_state.init(conf, config_path=cli.path)
    try:
        if cli.command == "dump-config":
            sys.stdout.write(to_text(app_state.get_config(state)))
        elif cli.command == "dump-schema":
            from .app import dump_schema

            sys.stdout.write(dump_schema(state) + "\n")
        else:  # "run"
            from .app import run

            run(state)
    finally:
        app_state.destroy(state)


__all__ = ["CLI", "main", "read_cli_show_help"]