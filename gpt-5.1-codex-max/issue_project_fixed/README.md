# fake-useragent Issue #440 Fix

This folder contains a patched build of `fake-useragent` that removes the spurious fallback warnings seen in Issue #440 when filtering by browser or platform.

## Layout
- `src/fake_useragent/` – fixed library source and bundled data.
- `fixed_version.py` – quick demo showing the fixed behavior.
- `tests/` – pytest suite covering the regression and edge cases.

## Quick start
1. (Optional) Create a virtual environment and activate it.
2. Install test dependency if you plan to run tests: `pip install pytest`.
3. Run the demo: `python fixed_version.py` from this directory. The output should contain user agents only—no fallback warnings.

## Tests
Run from this directory:

```
python -m pytest tests -v
```

## What changed vs. original
- Browser and OS filters are now case-insensitive.
- Platform filter accepts common aliases like `pc` for `desktop`.
- Added guard for missing data and regression tests to prevent the warning regression.
