"""Validate a local Redis Sentinel high-availability lab."""
# ruff: noqa: E501

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    message: str

    def to_dict(self):
        return {"rule": self.rule, "message": self.message}


def load_compose(path):
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(data.get("services"), dict):
        raise ValueError("compose file must contain services")
    return data


def validate_compose(data):
    findings = []
    services = data.get("services") or {}
    redis_services = [
        name for name, svc in services.items() if "redis" in str((svc or {}).get("image", ""))
    ]
    sentinel_services = [name for name in services if "sentinel" in name]
    if not any("master" in name or name == "redis-primary" for name in services):
        findings.append(Finding("missing_primary", "define a redis primary service"))
    if len(sentinel_services) < 3:
        findings.append(
            Finding("sentinel_count", "run at least three sentinel services for quorum")
        )
    for name in sentinel_services:
        svc = services[name] or {}
        command = " ".join(str(c) for c in (svc.get("command") or []))
        if "sentinel" not in command and "redis-sentinel" not in str(svc.get("image", "")):
            findings.append(Finding("sentinel_command", f"{name} should run redis-sentinel"))
        ports = [str(p) for p in svc.get("ports", [])]
        if not any(p.split(":")[-1].strip('"') == "26379" for p in ports):
            findings.append(Finding("sentinel_port", f"{name} should publish its sentinel port"))
    if redis_services and not sentinel_services:
        findings.append(Finding("missing_sentinels", "redis services need sentinel companions"))
    return findings


def validate_sentinel_conf(text):
    findings = []
    if "sentinel monitor" not in text:
        findings.append(Finding("missing_monitor", "configure sentinel monitor for the primary"))
    if "sentinel down-after-milliseconds" not in text:
        findings.append(Finding("missing_down_after", "set sentinel down-after-milliseconds"))
    if "sentinel failover-timeout" not in text:
        findings.append(Finding("missing_failover_timeout", "set sentinel failover-timeout"))
    return findings


def validate_files(compose_path, sentinel_conf_path):
    findings = validate_compose(load_compose(compose_path))
    findings += validate_sentinel_conf(Path(sentinel_conf_path).read_text(encoding="utf-8"))
    return findings


FAILOVER_SCRIPT = """#!/bin/sh\nset -eu\n# Run from the lab directory after docker compose up.\nfor s in sentinel-1 sentinel-2 sentinel-3; do\n  docker compose exec -T $s redis-cli -p 26379 INFO sentinel | grep -E '^(master0|flags)' || true\ndone\ndocker compose exec -T redis-primary redis-cli DEBUG SLEEP 30 &\nFIRST=$!\nsleep 2\ndocker compose exec -T sentinel-1 redis-cli -p 26379 SENTINEL FAILOVER mymaster || true\nwait $FIRST || true\n"""
