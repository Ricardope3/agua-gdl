---
paths:
  - ".github/**"
---

# .github/: CI workflows

- Workflow-level keys (`concurrency`, `permissions`, `defaults`, `env`, `jobs`) are top-level siblings of `on:`/`jobs:`, never nested under `on:`: YAML parses either shape, but GitHub reads a nested `concurrency:` as an unknown trigger and every run fails at once with a workflow file issue and no jobs. `yaml.safe_load` can't tell the two apart; `scripts/check_docs.py` checks the structure of every workflow file.
- In `gh … --json author` and `--json comments`, a bot's `.author.login` is `app/<name>` for an issue's or PR's author and `<name>` for a comment's; only the REST API (`gh api`) says `<name>[bot]`. A workflow that compares `.author.login` with `<name>[bot]` never finds its own issue (siapa-watch opened 81 for one SIAPA change); `scripts/check_docs.py` fails on that comparison.
