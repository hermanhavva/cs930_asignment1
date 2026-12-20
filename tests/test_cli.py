"""Check documented commands and failure exit codes through the real CLI."""

import json
import subprocess
import sys

import pytest


def command(*arguments):
    return subprocess.run(
        [sys.executable, "-m", "champ_experiment", *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("encoding", ["little", "big"])
def test_demo_and_verify_round_trip(tmp_path, encoding):
    output = tmp_path / "collision.json"
    result = command("demo", "--encoding", encoding, "--output", str(output))
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["status"] == "complete"
    assert data["certificate"]["encoding"] == encoding
    replay = command("verify", str(output))
    assert replay.returncode == 0, replay.stderr
    assert json.loads(replay.stdout)["digest_hex"] == data["certificate"]["digest_hex"]


def test_cli_budget_and_bad_inputs(tmp_path):
    exhausted = command("demo", "--max-samples", "1")
    assert exhausted.returncode == 2
    assert json.loads(exhausted.stdout)["status"] == "exhausted"
    invalid = command("demo", "--prime", "9")
    assert invalid.returncode == 1 and "composite" in invalid.stderr
    malformed = tmp_path / "bad.json"
    malformed.write_text("{broken")
    rejected = command("verify", str(malformed))
    assert rejected.returncode == 1 and "Traceback" not in rejected.stderr
