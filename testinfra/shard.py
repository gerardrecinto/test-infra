"""Split test files across shards by how long they took last time, so shards finish together."""
import statistics


def balance(timings, files, shards):
    """Longest-first greedy. Files with no timing get the median so a new test does not land last by default.

    Returns a list of `shards` lists of files. Deterministic for the same input.
    """
    if shards < 1:
        raise ValueError("shards must be at least 1")
    known = [timings[f] for f in files if f in timings]
    default = statistics.median(known) if known else 1.0
    weight = {f: timings.get(f, default) for f in files}
    buckets, loads = [[] for _ in range(shards)], [0.0] * shards
    for f in sorted(files, key=lambda f: (-weight[f], f)):
        i = loads.index(min(loads))
        buckets[i].append(f)
        loads[i] += weight[f]
    return [sorted(b) for b in buckets]


def imbalance(timings, buckets):
    """Slowest shard divided by the average; 1.0 is perfect."""
    loads = [sum(timings.get(f, 0) for f in b) for b in buckets]
    avg = sum(loads) / len(loads)
    return max(loads) / avg if avg else 1.0


def timings_from_playwright_json(report):
    """Sum test durations per spec file, in seconds, from `--reporter=json` output."""
    out = {}

    def walk(suite, file=None):
        file = suite.get("file", file)
        for spec in suite.get("specs", []):
            for t in spec.get("tests", []):
                for r in t.get("results", []):
                    out[file] = out.get(file, 0.0) + r.get("duration", 0) / 1000
        for s in suite.get("suites", []):
            walk(s, file)

    for s in report.get("suites", []):
        walk(s)
    return out
