# test-infra-lab

**Live site:** [https://gerardrecinto.github.io/test-infra/](https://gerardrecinto.github.io/test-infra/)

Tools for keeping a test suite fast and trusted: a Playwright and Pytest setup, a sharder that splits spec files by how long they took last time, flaky test detection from JUnit history, and an HTML report, all run in GitHub Actions.

It is for engineers who run CI for other engineers. The demo app is a small todo page and the suites are small; it shows the method, not results at company scale.

## Run it

Needs Python 3.10 or later, and Node 20 or later for the browser tests. About 3 minutes the first time.

```bash
git clone https://github.com/gerardrecinto/test-infra-lab.git && cd test-infra-lab
python3 -m pip install pytest
python3 -m pytest -q                      # 9 tests for the tooling, no browser needed

cd e2e && npm install && npx playwright install chromium
npx playwright test                       # 8 browser tests; writes results/report.json and results/junit.xml
cd .. && python3 -m testinfra timings e2e/results/report.json > timings.json
python3 -m testinfra shard --timings timings.json --shards 2 --index 1 a11y.spec.ts filter.spec.ts persist.spec.ts todo.spec.ts   # prints the files for shard 1
```

If the browser tests fail with "Executable doesn't exist", run `npx playwright install chromium` again; the download can be interrupted.

## What each part does

| Part | What it does |
|---|---|
| `testinfra shard` | Gives each shard its spec files, longest first onto the lightest shard, from last run's timings. A file with no timing gets the median. Same input, same split. |
| `testinfra flaky` | Reads JUnit files. A test that passed and failed on the same commit is flaky. A test that starts failing on a new commit is a regression, and one failing in every run is broken, not flaky. |
| `testinfra report` | Writes an HTML page: slowest files, shard loads, flaky tests, broken tests. Test names are escaped. |
| `e2e/` | Playwright in TypeScript: role and label locators, web-first assertions, no fixed sleeps, one retry in CI, traces kept on failure. |

## CI

`.github/workflows/ci.yml` runs the tooling tests, then the browser suite as two shards chosen by the sharder from `timings.json`, then merges the JUnit files and builds the report as an artifact.

## Limits

- Sharding is by file. One very large file would limit the balance; split it, or shard by test.
- Flaky detection needs several runs on the same commit, such as CI retries or reruns. With one run per commit it finds nothing.
- Chromium only. No mobile or performance tests.
- The demo suite is eight tests.

MIT license.
