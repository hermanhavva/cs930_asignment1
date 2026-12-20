import json

import pytest

from champ_experiment.experiments import (
    plot_results,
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


def test_plot_results_creates_new_directories(tmp_path):
    source = config(tmp_path)
    output = tmp_path / "trials.jsonl"
    run_campaign(source, output, allow_dirty=True)
    first = plot_results(output)
    original = (first / "samples.png").read_bytes()
    second = plot_results(output)
    assert first != second
    assert (first / "samples.png").read_bytes() == original
    assert (second / "summary.json").exists()
    with pytest.raises(FileExistsError):
        plot_results(output, first)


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


def test_interrupted_campaign_resumes_only_missing_trials(tmp_path, monkeypatch):
    import champ_experiment.experiments as experiments

    source = config(tmp_path)
    output = tmp_path / "trials.jsonl"
    original = experiments.search
    calls = []

    def interrupt(model, **options):
        calls.append(options["seed"])
        if len(calls) == 2:
            raise KeyboardInterrupt
        return original(model, **options)

    monkeypatch.setattr(experiments, "search", interrupt)
    with pytest.raises(KeyboardInterrupt):
        run_campaign(source, output, allow_dirty=True)
    first_line = output.read_bytes()
    assert [row["seed"] for row in read_records(output)] == [1]
    monkeypatch.setattr(experiments, "search", original)
    assert run_campaign(source, output, allow_dirty=True)["records"] == 2
    assert output.read_bytes().startswith(first_line)
    assert [row["seed"] for row in read_records(output)] == [1, 2]


def test_error_trials_are_preserved_without_silent_retry(tmp_path, monkeypatch):
    import champ_experiment.experiments as experiments

    def broken(*args, **kwargs):
        raise RuntimeError("controlled failure")

    monkeypatch.setattr(experiments, "search", broken)
    source = config(tmp_path)
    output = tmp_path / "trials.jsonl"
    assert run_campaign(source, output, allow_dirty=True)["outcomes"] == {"error": 2}
    before = output.read_bytes()
    assert "controlled failure" in read_records(output)[0]["error"]
    run_campaign(source, output, allow_dirty=True)
    assert output.read_bytes() == before


def test_resume_rejects_changed_code_and_tampered_certificate(tmp_path, monkeypatch):
    import champ_experiment.experiments as experiments

    source = config(tmp_path)
    output = tmp_path / "trials.jsonl"
    run_campaign(source, output, allow_dirty=True)
    original_hash = experiments._code_hash
    monkeypatch.setattr(experiments, "_code_hash", lambda: "changed")
    with pytest.raises(ValueError, match="code changed"):
        run_campaign(source, output, allow_dirty=True)
    monkeypatch.setattr(experiments, "_code_hash", original_hash)
    first = read_records(output)[0]
    certificate = output.parent / first["certificate"]
    data = json.loads(certificate.read_text())
    data["digest_hex"] = "00"
    certificate.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="digest"):
        run_campaign(source, output, allow_dirty=True)
