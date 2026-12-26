# Contributing to Gramify

Thanks for helping improve Gramify. Keep changes focused and avoid adding
public API surface unless a concrete use case requires it.

## Development setup

~~~bash
python -m pip install -e ".[test,requests]"
python -m pytest -q --cov=gramify --cov-report=term-missing
~~~

The CI workflow tests Python 3.9–3.13, builds wheel and source archives, and
runs Bandit plus pip-audit. The overall test coverage must remain at or above
80%.

## Formatting hooks

Install and activate the optional pre-commit hooks:

~~~bash
python -m pip install pre-commit
pre-commit install
~~~

The configured hooks are Black, isort, and flake8. They run on staged Python
files during commits. Run them manually on changed files with:

~~~bash
pre-commit run
~~~

## Pull requests

- Add or update regression tests for behavior changes.
- Update the English, Russian, and Ukrainian documentation when user-facing
  behavior or examples change.
- Never include real bot tokens, personal data, or production database files.
- Do not claim performance improvements without reproducible measurements.
- Keep package version changes and release tags for actual runtime package
  releases; documentation-only changes do not require a new package version.
