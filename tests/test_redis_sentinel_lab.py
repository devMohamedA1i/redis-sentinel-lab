from pathlib import Path

from infra_redis_sentinel_lab import FAILOVER_SCRIPT, validate_files
from infra_redis_sentinel_lab.cli import main


def good_lab(tmp_path):
    compose = tmp_path / "docker-compose.yml"
    conf = tmp_path / "sentinel.conf"
    root = Path(__file__).parents[1]
    compose.write_text(root.joinpath("docker-compose.yml").read_text())
    conf.write_text(root.joinpath("sentinel.conf").read_text())
    return compose, conf


def test_validate_bundled_lab(tmp_path):
    compose, conf = good_lab(tmp_path)
    assert validate_files(compose, conf) == []


def test_missing_sentinels_flagged(tmp_path):
    compose, conf = good_lab(tmp_path)
    compose.write_text("services:\n  redis-primary:\n    image: redis:7-alpine\n")
    rules = {f.rule for f in validate_files(compose, conf)}
    assert "sentinel_count" in rules


def test_failover_script_and_cli(tmp_path, capsys):
    assert "SENTINEL FAILOVER" in FAILOVER_SCRIPT
    compose, conf = good_lab(tmp_path)
    assert (
        main(
            [
                "validate",
                "--compose",
                str(compose),
                "--sentinel-conf",
                str(conf),
                "--fail-on-findings",
            ]
        )
        == 0
    )
