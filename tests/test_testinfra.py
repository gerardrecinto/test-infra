import json
import subprocess
import sys

import pytest

from testinfra import flaky, report, shard


def test_balance_puts_the_longest_files_on_different_shards():
    t = {"a": 100, "b": 90, "c": 10, "d": 10, "e": 10}
    buckets = shard.balance(t, list(t), 2)
    assert {"a", "b"} != set(buckets[0]) and sum(t[f] for f in buckets[0]) in (110, 120)
    assert sorted(f for b in buckets for f in b) == sorted(t)


def test_balance_beats_splitting_by_count():
    t = {f"slow{i}": 60 for i in range(2)} | {f"fast{i}": 5 for i in range(6)}
    by_count = [list(t)[0::2], list(t)[1::2]]
    smart = shard.balance(t, list(t), 2)
    assert shard.imbalance(t, smart) <= shard.imbalance(t, by_count)
    assert shard.imbalance(t, smart) < 1.1


def test_new_files_get_the_median_not_zero():
    t = {"a": 30, "b": 30}
    buckets = shard.balance(t, ["a", "b", "new1", "new2"], 2)
    assert all(len(b) == 2 for b in buckets)


def test_balance_is_deterministic_and_validates():
    t = {"a": 5, "b": 5, "c": 5}
    assert shard.balance(t, list(t), 2) == shard.balance(t, list(reversed(list(t))), 2)
    with pytest.raises(ValueError):
        shard.balance(t, list(t), 0)


def test_playwright_json_timings():
    rep = {"suites": [{"file": "a.spec.ts", "suites": [{"specs": [
        {"tests": [{"results": [{"duration": 1500}, {"duration": 500}]}]}]}]},
        {"file": "b.spec.ts", "specs": [{"tests": [{"results": [{"duration": 250}]}]}]}]}
    assert shard.timings_from_playwright_json(rep) == {"a.spec.ts": 2.0, "b.spec.ts": 0.25}


def junit(path, commit, results):
    cases = "".join(f'<testcase classname="t" name="{n}">' + ("<failure/>" if r == "fail" else "") + "</testcase>"
                    for n, r in results.items())
    path.write_text(f'<testsuite><properties><property name="commit" value="{commit}"/></properties>{cases}</testsuite>')


def test_flaky_means_mixed_results_on_one_commit(tmp_path):
    junit(tmp_path / "1.xml", "c1", {"stable": "pass", "wobbly": "pass", "broken": "fail"})
    junit(tmp_path / "2.xml", "c1", {"stable": "pass", "wobbly": "fail", "broken": "fail"})
    junit(tmp_path / "3.xml", "c2", {"stable": "pass", "wobbly": "pass", "broken": "fail"})
    runs = flaky.read_runs(str(tmp_path / "*.xml"))
    found = flaky.find_flaky(runs)
    assert set(found) == {"t::wobbly"}
    assert found["t::wobbly"]["commits"] == ["c1"] and found["t::wobbly"]["fail_rate"] == 0.333
    assert flaky.consistently_failing(runs) == ["t::broken"]


def test_a_regression_is_not_called_flaky(tmp_path):
    junit(tmp_path / "1.xml", "c1", {"x": "pass"})
    junit(tmp_path / "2.xml", "c2", {"x": "fail"})  # changed commit: a real break
    assert flaky.find_flaky(flaky.read_runs(str(tmp_path / "*.xml"))) == {}


def test_report_escapes_html():
    out = report.render({"<b>.ts": 1.0}, [["<b>.ts"]], {}, [])
    assert "<b>.ts" not in out and "&lt;b&gt;.ts" in out


def test_cli_shard_prints_one_shard(tmp_path):
    tf = tmp_path / "t.json"
    tf.write_text(json.dumps({"a.ts": 10, "b.ts": 1}))
    r = subprocess.run([sys.executable, "-m", "testinfra", "shard", "--timings", str(tf), "--shards", "2", "--index", "1", "a.ts", "b.ts"],
                       capture_output=True, text=True)
    assert r.stdout.split() == ["a.ts"]
    bad = subprocess.run([sys.executable, "-m", "testinfra", "shard", "--timings", str(tf), "--shards", "2", "--index", "3", "a.ts"],
                         capture_output=True, text=True)
    assert bad.returncode == 2
