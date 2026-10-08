# Contributing to Remit

Thanks for helping. Remit is small on purpose, so the best contributions are bug reports with a minimal
program, new example hosts, and checker or runtime fixes with a test.

## Set up

```bash
git clone https://github.com/mrpacstar2-oss/remit && cd remit
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[mcp,dev]"
python -m pytest -q tests baselines
```

## Before you open a PR

- Add or update a test in `tests/` (checker diagnostics, runtime behaviour or CLI regressions).
- Run `python -m pytest -q tests baselines`, and `remit fmt --check` on any `.rmt` or `.rmti` you touched.
- Keep the guarantees honest: if a change weakens what the checker proves, say so in the PR and in
  `docs/LANGUAGE_SPEC.md`.
- Windows matters: open text files as UTF-8, do not assume the current directory is on the same drive as the
  program, and keep CLI output working on a cp1252 console.
- One change per PR. Small PRs get reviewed faster.

## Reporting a bug

Use the issue template. A bug report is best as `host.rmti`, `policy.toml`, a `.rmt` of a few lines, the command
you ran and the output. For a security-relevant bypass (a program that gets an untrusted value into a `deny`
parameter, or spends past the policy) open a private security advisory instead of a public issue.

## Licence

By contributing you agree that your contribution is licensed under Apache-2.0.
