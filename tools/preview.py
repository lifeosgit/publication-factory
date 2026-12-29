"""Export a readable local proof only after validating the packet."""
import argparse
import html
import sys
from pathlib import Path

from check import inspect_packet, require


def render(handoff, plan):
    packet, drafts, receipt = inspect_packet(handoff, plan)
    digest = receipt["handoff_sha256"]
    plan_digest = receipt["plan_sha256"]
    escape = html.escape
    facts = {f["id"]: f for f in packet["facts"]}
    result = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Draft proof</title><style>
body{margin:auto;max-width:48rem;padding:5vw;background:#faf7ef;color:#122f31;font:17px/1.6 system-ui;overflow-wrap:anywhere}
b{letter-spacing:.08em;color:#943d20}section{border-top:2px solid;padding:1rem 0;break-inside:avoid}
article{white-space:pre-wrap;background:#fff;padding:1.25rem;border-left:4px solid #1f7777}
li,footer{font-size:.9rem}h1{font: bold 2.4rem Georgia}h2{font-size:1.25rem}footer{padding-top:1rem}</style>
<body><b>PREVIEW ONLY / NO DELIVERY</b>''',
              f'<h1>{escape(packet["brand"])}</h1><p>{escape(packet["objective"])}</p>',
              f'<p>{escape(packet["job_id"])} · revision {packet["revision"]}</p>']
    for row in drafts["placements"]:
        result += [f'<section><h2>{escape(row["target"])}</h2>',
                   f'<article>{escape(row["text"])}</article>',
                   '<p>Assets · ' + escape(", ".join(row["asset_ids"])) + '</p><ul>']
        for key in row["fact_ids"]:
            fact = facts[key]
            result.append(f'<li>{escape(fact["text"])} — {escape(fact["source"])}</li>')
        result.append('</ul></section>')
    result.append(f'<footer>Verify every claim before use. Handoff SHA-256 · {digest}<br>Plan SHA-256 · {plan_digest}</footer></body></html>')
    return "\n".join(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("handoff", type=Path)
    p.add_argument("plan", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    try:
        require(args.output.suffix.lower() == ".html", "choose a new .html path")
        proof = render(args.handoff, args.plan)
        with args.output.open("x", encoding="utf-8") as out:
            out.write(proof)
    except (ValueError, OSError, RuntimeError) as exc:
        sys.exit("HOLD: " + str(exc))
