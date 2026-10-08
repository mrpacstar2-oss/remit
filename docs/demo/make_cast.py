"""Record the README demo as an asciicast v2 file from real `remit` output (no network, no spend).

    python docs/demo/make_cast.py            # writes docs/demo/remit-demo.cast
    asciinema play docs/demo/remit-demo.cast
    agg docs/demo/remit-demo.cast docs/demo/remit-demo.gif   # GIF for the README (https://github.com/asciinema/agg)
    asciinema upload docs/demo/remit-demo.cast               # hosted player
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CWD = os.path.join(ROOT, "examples", "media_spend")
ENV = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"), PYTHONUTF8="1", NO_COLOR="1")

STEPS = [
    ("# 1. an AI-written program. Before it runs: what can it do, and what is the worst case?", None),
    ("remit check spend.rmt", ["check", "spend.rmt"]),
    ("# 2. the model 'improves' it: 6 videos and a bigger budget. Blocked by the owner's policy.", None),
    ("remit check spend_widened.rmt", ["check", "spend_widened.rmt"]),
    ("# 3. an edit that skips the review step before paying for video. Rejected at compile time.", None),
    ("remit check spend_skip_review.rmt", ["check", "spend_skip_review.rmt"]),
    ("# 4. the safe one runs on offline fixtures: nothing paid, full trace.", None),
    ("remit run spend.rmt -i subject=lighthouse -i brief=notes -i 'styles=[\"calm\",\"storm\"]' "
     "--fixtures fixtures/test_pass.json", ["run", "spend.rmt", "-i", "subject=lighthouse", "-i", "brief=notes",
                                            "-i", 'styles=["calm","storm"]', "--fixtures", "fixtures/test_pass.json"]),
]


def main():
    events, t = [], 0.5
    prompt = "\x1b[32m$\x1b[0m "
    for text, args in STEPS:
        events.append((t, prompt))
        t += 0.3
        for ch in text:
            events.append((t, ch))
            t += 0.025 if args else 0.012
        events.append((t, "\r\n"))
        t += 0.4
        if args:
            r = subprocess.run([sys.executable, "-m", "remit", *args], cwd=CWD, env=ENV, capture_output=True,
                               text=True, encoding="utf-8")
            out = (r.stdout + r.stderr).replace(os.path.join(ROOT, "examples", "media_spend") + os.sep, "")
            for line in out.rstrip().splitlines():
                events.append((t, line.replace("\\", "/") + "\r\n"))
                t += 0.06
            t += 2.2
        else:
            t += 0.5
    header = {"version": 2, "width": 110, "height": 32, "timestamp": 0, "title": "Remit: check an AI-written program before it runs"}
    with open(os.path.join(HERE, "remit-demo.cast"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(header) + "\n")
        for ts, data in events:
            f.write(json.dumps([round(ts, 3), "o", data]) + "\n")
    print("wrote docs/demo/remit-demo.cast", len(events), "events,", round(t, 1), "s")


if __name__ == "__main__":
    main()
