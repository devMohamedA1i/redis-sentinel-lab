"""CLI for infra-redis-sentinel-lab."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import FAILOVER_SCRIPT, validate_files


def build_parser():
    p = argparse.ArgumentParser(
        prog="infra-redis-sentinel-lab",
        description="Validate a local Redis Sentinel high-availability lab.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate", help="validate compose and sentinel config")
    v.add_argument("--compose", type=Path, default=Path("docker-compose.yml"))
    v.add_argument("--sentinel-conf", type=Path, default=Path("sentinel.conf"))
    v.add_argument("--json", action="store_true")
    v.add_argument("--fail-on-findings", action="store_true")
    sub.add_parser("failover-script", help="print the failover test script")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "failover-script":
            sys.stdout.write(FAILOVER_SCRIPT)
            return 0
        findings = validate_files(args.compose, args.sentinel_conf)
        if args.json:
            print(json.dumps([f.to_dict() for f in findings], indent=2))
        else:
            for finding in findings:
                print(f"{finding.rule}: {finding.message}")
            print(f"findings: {len(findings)}")
        return 1 if args.fail_on_findings and findings else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
