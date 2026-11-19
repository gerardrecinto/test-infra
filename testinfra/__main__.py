import argparse
import json
import sys

from . import flaky, report, shard


def main(argv=None):
    p = argparse.ArgumentParser(prog="testinfra")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("timings", help="turn a Playwright JSON report into per-file seconds")
    s.add_argument("report")
    s = sub.add_parser("shard", help="print the files for one shard, one per line")
    s.add_argument("--timings", required=True)
    s.add_argument("--shards", type=int, required=True)
    s.add_argument("--index", type=int, required=True, help="1-based shard number")
    s.add_argument("files", nargs="+")
    s = sub.add_parser("flaky", help="find flaky tests in JUnit files")
    s.add_argument("pattern")
    s.add_argument("--min-runs", type=int, default=2)
    s = sub.add_parser("report", help="write an HTML report")
    s.add_argument("--timings", required=True)
    s.add_argument("--junit", required=True)
    s.add_argument("--shards", type=int, default=2)
    s.add_argument("--out", default="report.html")
    s.add_argument("files", nargs="+")
    a = p.parse_args(argv)

    if a.cmd == "timings":
        print(json.dumps(shard.timings_from_playwright_json(json.load(open(a.report))), indent=2, sort_keys=True))
    elif a.cmd == "shard":
        if not 1 <= a.index <= a.shards:
            print(f"index must be 1 to {a.shards}", file=sys.stderr)
            return 2
        buckets = shard.balance(json.load(open(a.timings)), a.files, a.shards)
        print("\n".join(buckets[a.index - 1]))
    elif a.cmd == "flaky":
        runs = flaky.read_runs(a.pattern)
        found = flaky.find_flaky(runs, a.min_runs)
        print(json.dumps(found, indent=2, sort_keys=True))
        broken = flaky.consistently_failing(runs)
        if broken:
            print("failing every run (not flaky):", ", ".join(broken), file=sys.stderr)
    elif a.cmd == "report":
        timings = json.load(open(a.timings))
        runs = flaky.read_runs(a.junit)
        buckets = shard.balance(timings, a.files, a.shards)
        open(a.out, "w").write(report.render(timings, buckets, flaky.find_flaky(runs), flaky.consistently_failing(runs)))
        print("wrote", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
