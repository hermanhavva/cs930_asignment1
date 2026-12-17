import json

import pytest

from champ_experiment.experiments import (
    read_config,
    read_records,
    run_campaign,
    summarize,
)


def config(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            dict(
                schema=1,
                campaign="test",
                primes=[101],
                seeds=[1, 2],
                encoding="little",
                max_samples=104,
                timeout_seconds=10,
            )
        )
    )
    return path


def test_resume_and_campaign_integrity(tmp_path):
    source = config(tmp_path)
    output = tmp_path / "trials.jsonl"
    result = run_campaign(source, output, allow_dirty=True)
    assert result == {"records": 2, "outcomes": {"complete": 2}}
    before = output.read_bytes()
    assert run_campaign(source, output, allow_dirty=True) == result
    assert output.read_bytes() == before
    summary = summarize(read_records(output))
    assert summary[0]["outcomes"] == {"complete": 2}
    modified = json.loads(source.read_text())
    modified["seeds"].append(3)
    source.write_text(json.dumps(modified))
    with pytest.raises(ValueError, match="changed"):
        run_campaign(source, output, allow_dirty=True)


def test_reject_duplicate_or_broken_records(tmp_path):
    source = config(tmp_path)
    output = tmp_path / "trials.jsonl"
    run_campaign(source, output, allow_dirty=True)
    first = output.read_text().splitlines()[0]
    output.write_text(first + "\n" + first + "\n")
    with pytest.raises(ValueError, match="duplicate"):
        read_records(output)
    output.write_text('{"prime":')
    with pytest.raises(ValueError, match="line 1"):
        read_records(output)


def test_config_and_exhaustion_summary(tmp_path):
    path = config(tmp_path)
    data = json.loads(path.read_text())
    data["seeds"] = [1, 1]
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="distinct"):
        read_config(path)
    row = {"prime": 101, "status": "exhausted", "unique_samples": 1}
    summary = summarize([row])[0]
    assert summary["outcomes"] == {"exhausted": 1}
    assert summary["success_only_samples"] is None
    assert summary["exhausted_samples"] == [1]
