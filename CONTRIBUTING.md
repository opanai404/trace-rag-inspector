# Contributing

Thanks for considering a contribution to TraceRAG Inspector.

## Development Setup

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest
```

## Scope

Good first contributions stay close to the prototype goals:

- improve citation transparency;
- add small, fictional corpus examples;
- tighten tests around retrieval scoring and API contracts;
- improve dashboard accessibility and responsive behavior;
- document limitations clearly.

Avoid adding external model providers, vector databases, telemetry, or benchmark
claims without a separate design discussion.

## Pull Requests

- Keep changes focused.
- Add or update tests for behavior changes.
- Do not include real customer, policy, claim, or private data.
- Keep demo content clearly labeled as fictional.
