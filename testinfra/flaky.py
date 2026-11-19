"""Find tests that pass and fail on the same commit, and keep a quarantine list."""
import glob
import xml.etree.ElementTree as ET


def read_runs(pattern):
    """Each JUnit file is one run. The commit comes from the <testsuite> property named commit.
    Returns a list of (commit, {test_id: 'pass'|'fail'}).
    """
    runs = []
    for path in sorted(glob.glob(pattern)):
        root = ET.parse(path).getroot()
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        for s in suites:
            props = {p.get("name"): p.get("value") for p in s.iter("property")}
            results = {}
            for case in s.findall("testcase"):
                tid = f"{case.get('classname', '')}::{case.get('name')}"
                if case.find("skipped") is not None:
                    continue
                results[tid] = "fail" if (case.find("failure") is not None or case.find("error") is not None) else "pass"
            runs.append((props.get("commit", "unknown"), results))
    return runs


def find_flaky(runs, min_runs=2):
    """A test is flaky if, for at least one commit, it has both passed and failed.

    Returns {test_id: {"commits": [...], "fail_rate": float, "runs": int}}.
    """
    by_commit = {}
    totals = {}
    for commit, results in runs:
        for tid, r in results.items():
            by_commit.setdefault(tid, {}).setdefault(commit, set()).add(r)
            t = totals.setdefault(tid, [0, 0])
            t[0] += 1
            t[1] += r == "fail"
    out = {}
    for tid, commits in by_commit.items():
        mixed = sorted(c for c, seen in commits.items() if seen == {"pass", "fail"})
        if mixed and totals[tid][0] >= min_runs:
            out[tid] = {"commits": mixed, "fail_rate": round(totals[tid][1] / totals[tid][0], 3), "runs": totals[tid][0]}
    return out


def consistently_failing(runs):
    """Tests that failed in every run. These are broken, not flaky, and should not be quarantined."""
    tally = {}
    for _, results in runs:
        for tid, r in results.items():
            tally.setdefault(tid, set()).add(r)
    return sorted(t for t, seen in tally.items() if seen == {"fail"})
