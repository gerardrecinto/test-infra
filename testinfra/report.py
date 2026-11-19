import html


def render(timings, buckets, flaky, broken):
    rows = "".join(f"<tr><td>{html.escape(f)}</td><td>{s:.1f}</td></tr>"
                   for f, s in sorted(timings.items(), key=lambda kv: -kv[1])[:10])
    shard_rows = "".join(
        f"<tr><td>{i + 1}</td><td>{sum(timings.get(f, 0) for f in b):.1f}</td><td>{html.escape(', '.join(b))}</td></tr>"
        for i, b in enumerate(buckets))
    flaky_rows = "".join(f"<tr><td>{html.escape(t)}</td><td>{v['fail_rate']:.0%}</td><td>{v['runs']}</td></tr>"
                         for t, v in sorted(flaky.items())) or "<tr><td colspan=3>none</td></tr>"
    broken_list = "".join(f"<li>{html.escape(t)}</li>" for t in broken) or "<li>none</li>"
    return f"""<!doctype html><meta charset=utf-8><title>Test report</title>
<style>body{{font:15px system-ui;max-width:52rem;margin:2rem auto;padding:0 1rem}}table{{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}}
td,th{{border-bottom:1px solid #ccc;padding:.3rem .5rem;text-align:left}}</style>
<h1>Test report</h1><h2>Slowest files (seconds)</h2><table><tr><th>file<th>s</table>
<table>{rows}</table><h2>Shards</h2><table><tr><th>#<th>seconds<th>files</tr>{shard_rows}</table>
<h2>Flaky (passed and failed on one commit)</h2><table><tr><th>test<th>fail rate<th>runs</tr>{flaky_rows}</table>
<h2>Failing in every run (broken, not flaky)</h2><ul>{broken_list}</ul>"""
