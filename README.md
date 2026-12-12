# infra-redis-sentinel-lab

Local Redis Sentinel high-availability sandbox with a primary, replica, three sentinels, validation, and failover-testing script.

Built in Python for DevOps, application security, and backend infrastructure—container-ready, auditable, and tested offline.

## Problem

Failover behaviour is hard to learn without a safe lab. This kit defines the topology and checks quorum/ports/configuration before you break the primary on purpose.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Validate the lab:

```bash
infra-redis-sentinel-lab validate --compose docker-compose.yml --sentinel-conf sentinel.conf --fail-on-findings
```

3. Run and test failover:

```bash
docker compose up -d
infra-redis-sentinel-lab failover-script > /tmp/failover.sh && sh /tmp/failover.sh
```

## Architecture

One primary and one replica run Redis 7. Three sentinel services monitor `mymaster` with quorum 2, a 5s down-after threshold, and a 60s failover timeout. The script stalls the primary and asks sentinel-1 to trigger failover.

## Usage

```python
from infra_redis_sentinel_lab import validate_files

print(validate_files("docker-compose.yml", "sentinel.conf"))
```

CLI commands: `validate [--compose PATH] [--sentinel-conf PATH] [--json] [--fail-on-findings]` and `failover-script`.

## License

Apache-2.0. See [LICENSE](LICENSE).
