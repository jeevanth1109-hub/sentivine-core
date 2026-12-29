# Contributing

Thanks for your interest in Sentivine Core.

## Development setup
- Python 3.10 or newer
- Git

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Pull requests
- Keep changes focused and explain the problem they solve.
- Add or update tests for behavior changes.
- Document limitations, especially where a score or heuristic could be mistaken for factual certainty.
- Avoid adding runtime dependencies without explaining why.
- Do not include credentials, private user data, or unlicensed assets.

By submitting a contribution, you agree to license your contribution under this repository's MIT License.
