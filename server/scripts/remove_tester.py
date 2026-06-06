#!/usr/bin/env python3
"""Remove tester token record from tokens.yaml."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from trackermcp.auth.token_manager import TokenManager  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    """Create CLI parser."""
    parser = argparse.ArgumentParser(description="Remove tester token from tokens.yaml")
    parser.add_argument("--id", required=True, help="Token id to remove")
    parser.add_argument(
        "--tokens-file",
        default="tokens.yaml",
        help="Path to tokens.yaml",
    )
    return parser

def main() -> int:
    """CLI entrypoint."""
    args = build_parser().parse_args()
    tokens_file = Path(args.tokens_file)
    token_manager = TokenManager(tokens_file)
    token_manager.remove_token(args.id)
    print(f"Tester token removed: {args.id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
