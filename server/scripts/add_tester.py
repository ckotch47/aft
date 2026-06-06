#!/usr/bin/env python3
"""Add tester token record to tokens.yaml."""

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
    parser = argparse.ArgumentParser(description="Add tester token to tokens.yaml")
    parser.add_argument("--id", required=True, help="Unique token id")
    parser.add_argument("--name", required=True, help="Display token name")
    parser.add_argument("--owner", required=True, help="Tester or owner name")
    parser.add_argument(
        "--tokens-file",
        default="tokens.yaml",
        help="Path to tokens.yaml",
    )
    parser.add_argument(
        "--scope",
        action="append",
        dest="scopes",
        help="Scope to grant. Can be passed multiple times.",
    )
    parser.add_argument(
        "--expires-at",
        default=None,
        help="Optional ISO timestamp for token expiration",
    )
    return parser

def main() -> int:
    """CLI entrypoint."""
    args = build_parser().parse_args()
    tokens_file = Path(args.tokens_file)
    token_manager = TokenManager(tokens_file)
    raw_token, token_record = token_manager.add_token(
        token_id=args.id,
        name=args.name,
        owner=args.owner,
        scopes=args.scopes,
        expires_at=args.expires_at,
    )

    print("Tester token added.")
    print(f"id: {token_record.id}")
    print(f"owner: {token_record.owner}")
    print(f"scopes: {', '.join(token_record.scopes)}")
    print(f"raw_token: {raw_token}")
    print("Save the raw token now. It will not be shown again.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
