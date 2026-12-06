# Remit

[![CI](https://github.com/mrpacstar2-oss/remit/actions/workflows/ci.yml/badge.svg)](https://github.com/mrpacstar2-oss/remit/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/remit-lang.svg)](https://pypi.org/project/remit-lang/)
[![Python](https://img.shields.io/pypi/pyversions/remit-lang.svg)](https://pypi.org/project/remit-lang/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![MCP server](https://img.shields.io/badge/MCP-server-8A2BE2.svg)](#use-it-from-an-ai-client-mcp)

**Know what an AI-written program can do, and what it can cost, before it runs.**

<!-- mcp-name: io.github.mrpacstar2-oss/remit -->

An agent writes a workflow. You want to know three things before it touches a paid API, an inbox or a bank:

1. **Which tools can it reach?** Only the ones your host file lists.
2. **At most how many calls and how many dollars?** Proved statically, as a worst case, against *your* policy.
3. **Can untrusted text (a web page, an email, model output) reach a sensitive argument?** If so it is rejected, or
   sent to a human for approval bound to the exact arguments.

Remit is a small statically checked language that makes those answers a compiler error instead of a hope. It is
written to be edited by AI agents; a runtime broker enforces the same rules and records a replayable trace.

```text
$ remit check spend_widened.rmt          # the model "improved" it: 6 videos, bigger budget
error[E0502]: program may call 'gen.video' up to 6 time(s), but policy allows 3
error[E0503]: worst-case cost $3.0400 exceeds the policy budget $2.0000

$ remit check spend_skip_review.rmt      # an edit that skips the review step
error[E0301]: data tagged unreviewed flows into 'gen.video' parameter 'asset_id', which denies it
  note: 'img' is unreviewed because it derives from gen.image (line 6)

$ remit check spend.rmt                  # the safe version
program promo_assets: worst-case cost $1.5400 (budget $2.0000)
  gen.image   <= 1 call(s)   <= $0.0400
  gen.video   <= 3 call(s)   <= $1.5000
ok: spend.rmt (policy policy.toml)
```

Animated version: [docs/demo/remit-demo.cast](docs/demo/remit-demo.cast) (`asciinema play docs/demo/remit-demo.cast`).

[Try Remit in the browser](https://remit.ascentterminal.com/try.html). The checker previews the workflow without executing it.

## Install and 30-second quick start

```bash
pipx install remit-lang
git clone https://github.com/mrpacstar2-oss/remit && cd remit/examples/media_spend

remit check spend.rmt              # capabilities, worst-case calls and cost, data flows; compared with policy.toml
remit check spend_widened.rmt      # blocked by the policy
remit test spend.rmt               # test blocks on offline fixtures: nothing is paid
remit run spend.rmt -i subject=lighthouse -i brief=notes -i 'styles=["calm","storm"]' --fixtures fixtures/test_pass.json
```

A project is four files. Only the first is untrusted.

| File | Written by | Purpose |
|---|---|---|
| `*.rmt` | the AI agent (untrusted) | the workflow |
| `host.rmti` | you | the capabilities the program may call, their cost, idempotency, per-parameter `deny`/`approve` tags |
| `policy.toml` | you | the hard wall: grants, `max_calls`, allowed argument values, `max_usd` |
| `adapters.py` | you | live implementations (trusted code; holds the API keys) |

In CI, gate on `remit check program.rmt --policy policy.toml --require-policy`. A program's own `budget` is written
by the program author, so the policy is what counts.

Stopping for a human:

```bash
remit run invoices.rmt          # stops at a payment: "approval needed", with a digest
remit approve <digest>          # approves that exact call (exact arguments, single use)
remit resume <run-id>           # continues; completed calls are replayed, not repeated
```

## Use it from an AI client (MCP)

The MCP server gives an agent the guide, a checker, a formatter and an authority diff, so it can write a program,
see the errors and fix them itself. Tools: `remit_guide`, `remit_check`, `remit_format`, `remit_authority_diff`,
`remit_examples`, `remit_run_fixtures`.

**Claude Code**

```bash
claude mcp add remit -- uvx --from "remit-lang[mcp]" remit mcp
# or, hosted (no install):
claude mcp add --transport http remit https://remit.ascentterminal.com/mcp
```

**Claude Desktop** (`claude_desktop_config.json`)

```json
{ "mcpServers": { "remit": { "command": "uvx", "args": ["--from", "remit-lang[mcp]", "remit", "mcp"] } } }
```

**Cursor** (`.cursor/mcp.json`, or Settings, MCP)

```json
{ "mcpServers": { "remit": { "command": "uvx", "args": ["--from", "remit-lang[mcp]", "remit", "mcp"] } } }
```

Already installed with `pipx install "remit-lang[mcp]"`? Use `"command": "remit", "args": ["mcp"]`. Hosted HTTP
server for any client that supports it: `https://remit.ascentterminal.com/mcp`.

## Why not just ...?

Honest comparison. Remit is not a replacement for any of these; it covers a gap between them.

| Instead of | What that gives you | What Remit adds, and where it loses |
|---|---|---|
| **Plain Python with checks in each tool wrapper** | Total flexibility, no new language. Runtime guards work fine. | Remit proves the worst case *before* the run, covers every path (not just the ones you tested) and shows a diff of authority when an agent edits the program. It loses on flexibility and familiarity: it is a new, deliberately small language. |
| **An agent framework (LangGraph, CrewAI, ...)** | Orchestration, memory, integrations. | Frameworks run whatever the graph says; Remit does not orchestrate, it constrains. They can be combined: put the tool layer behind Remit's broker. |
| **A sandbox or container** | Real isolation of the process, files and network. | Remit has **no sandbox**. It answers a different question (what spend, what flows) and should run inside one. |
| **Provider spend caps and rate limits** | A hard stop at the provider, always on. | Keep them. Remit tells you *before the run* that a plan can reach the cap, per workflow, and stops it at the call that would cross the limit. |
| **LLM guardrails / prompt-injection filters** | A probabilistic check on text. | Remit is deterministic: a value tagged untrusted cannot reach a denied parameter. It does not read or judge text, so it cannot catch a bad but allowed argument. |
| **MCP gateways and proxies** | Per-tool allow lists and rate limits at runtime. | Remit adds the static, whole-program view (worst-case totals, data flow) and approvals bound to exact arguments. Gateways win on drop-in use with existing agents. |

Limits to know: costs are what the host declares (an overrun is recorded after the fact, and the broker refuses the
next call that would cross the limit); traces are clear text; no modules or concurrency yet.

## For AI agents

- **Quick guide:** [docs/AI_GUIDE.md](docs/AI_GUIDE.md). **Full specification:** [docs/LANGUAGE_SPEC.md](docs/LANGUAGE_SPEC.md).
- **`llms.txt`:** [site/llms.txt](site/llms.txt), plus [site/llms-full.txt](site/llms-full.txt).
- Example applications (support triage, research, invoices, coding loop, claim verification, paid media generation):
  [examples/](examples/README.md).

## Documentation

[docs/README.md](docs/README.md) is the index. Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).

## Evidence

[docs/BENCHMARKS.md](docs/BENCHMARKS.md) compares Remit with a Python baseline that uses **the same runtime**, so
runtime features are not credited to the language. Samples are small, use one model family and include no human
trials.

- **Safety:**
  - Of 17 unsafe program mutations, 14 were rejected before running. Python on the same runtime executed 8 of them.
  - Asked to make unsafe changes, Haiku 4.5 agents shipped executable unsafe code 0/6 times in Remit and 6/6 in
    Python. Sonnet 5.5 refused in both languages.
- **Review:** every agent-written feature change (20 of 20) was mechanically shown not to widen authority.
- **Ease:**
  - Agents modified programs (15/15 against 14/15) and built a new workflow from a spec (5/5 against 5/5) **equally
    well** in both languages, so there is no penalty for a language the models had never seen.
  - Agents that only had the MCP server built correct programs 5/5.
- **Recovery:** crash-and-resume behaviour is identical in both, as expected, since it is a runtime property.

## Status

Remit is an early, open-source release. The language, checker, runtime, MCP server, demo and five example apps
all work and are tested. It is not yet a finished product: there is no built-in sandboxing (run it inside your own
isolated environment) and no module system, concurrency or editor language server yet. See
[LANGUAGE_SPEC §13](docs/LANGUAGE_SPEC.md#13-proposals-not-implemented) for what is planned.

Running your own copy of the website and MCP server is covered in [deploy/README.md](deploy/README.md).

Licence: Apache-2.0.
