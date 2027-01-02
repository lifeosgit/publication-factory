"""Check Blood Browser 0.1.14 on a synthetic product page.

Run in a disposable, network-disabled environment with a verified binary.
Pass the executable or an isolated wrapper as the only argument.
No downloads, server, URLs, browser profile, or third-party Python packages.
"""
import json
import subprocess
import sys

PAGE = """<!doctype html><meta charset="utf-8">
<h1>Demo Lamp</h1><p id="price">pending</p>
<button id="details">Show stock</button><span id="stock">unknown</span>
<script>
document.querySelector("#price").textContent = "12.50";
document.querySelector("#details").addEventListener("click", function () {
  document.querySelector("#stock").textContent = "0";
});
</script>"""
FIELDS = '{"name":"h1","price":"#price","stock":"#stock","discount":"#discount"}'
CLICK = '[{"click":"#details"}]'


def check(executable, command, *args, code=0):
    result = subprocess.run(
        [executable, command, "--html", PAGE, "--block-private-networks",
         "--timeout-ms", "800", *args],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=5, check=False,
    )
    if result.returncode != code or (code and result.stdout.strip()):
        raise SystemExit(f"Unexpected {command} outcome: {result.returncode}, "
                         f"{result.stderr[:180]!r}")
    return json.loads(result.stdout) if code == 0 else code


def smoke(executable):
    spec = ("--spec", FIELDS)
    pending = dict(name="Demo Lamp", price="pending", stock="unknown", discount=None)
    loaded = dict(pending, price="12.50")
    clicked = dict(loaded, stock="0")
    cases = [
        ("scripts off", "extract", spec + ("--no-js",), pending, 0),
        ("scripts on", "extract", spec, loaded, 0),
        ("click", "extract", spec + ("--actions", CLICK), clicked, 0),
        ("bad spec", "extract", ("--spec", "{"), 2, 2),
        ("missing control", "extract", spec + ("--actions", '[{"click":"#missing"}]'), 5, 5),
        ("JS error", "eval", ("--script", 'document.querySelector("#missing").textContent'), 6, 6),
    ]
    for run in (1, 2):
        for label, command, args, expected, code in cases:
            actual = check(executable, command, *args, code=code)
            if actual != expected:
                raise SystemExit(f"{label}: expected {expected!r}, got {actual!r}")
        print(f"Pass {run}: {len(cases)} checks OK")
    print(json.dumps(clicked, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -IB browser_smoke.py PATH_TO_BLOOD_BROWSER")
    smoke(sys.argv[1])
