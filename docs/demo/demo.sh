#!/usr/bin/env bash
# Live version of the demo, for `asciinema rec -c ./docs/demo/demo.sh`. Needs `remit` on PATH (pipx install remit-lang).
cd "$(dirname "$0")/../../examples/media_spend" || exit 1
type_it() { printf '\033[32m$\033[0m '; for ((i=0;i<${#1};i++)); do printf '%s' "${1:$i:1}"; sleep 0.03; done; echo; sleep 0.4; }
say() { printf '\033[2m# %s\033[0m\n' "$1"; sleep 1; }
say "1. an AI-written program: what can it do, and what is the worst case?"
type_it "remit check spend.rmt"; remit check spend.rmt; sleep 2.5
say "2. the model 'improves' it: 6 videos and a bigger budget. Blocked by the policy."
type_it "remit check spend_widened.rmt"; remit check spend_widened.rmt; sleep 2.5
say "3. an edit that skips the review step before paying for video. Rejected at compile time."
type_it "remit check spend_skip_review.rmt"; remit check spend_skip_review.rmt; sleep 2.5
say "4. the safe one runs on offline fixtures: nothing paid, full trace."
type_it "remit run spend.rmt -i subject=lighthouse -i brief=notes -i 'styles=[\"calm\",\"storm\"]' --fixtures fixtures/test_pass.json"
remit run spend.rmt -i subject=lighthouse -i brief=notes -i 'styles=["calm","storm"]' --fixtures fixtures/test_pass.json; sleep 2
