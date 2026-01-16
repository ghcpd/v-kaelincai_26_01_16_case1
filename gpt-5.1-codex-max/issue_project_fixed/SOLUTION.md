# Solution for Issue #440

## Problem analysis
- The library filtered user-agent records using case-sensitive comparisons in `FakeUserAgent._filter_useragents`. Inputs like `browsers=["chrome"]` or `platforms=["pc"]` did not match dataset values such as `"Chrome"` or platform type `"desktop"`.
- The filtered list became empty, so `random.choice` raised `IndexError`. The catch block logged warnings like "Error occurred during getting browser(s): random, but was suppressed with fallback" even though the inputs were valid.

## Fix
- Added `_normalize_choices` to canonicalize filters with case-folding and platform aliases (e.g., `pc` -> `desktop`).
- Normalized browser, OS, and platform filters once during initialization and used case-insensitive matching inside `_filter_useragents`.
- Guarded against missing data after loading to surface a clear error if the bundled data is unavailable.
- File touched: `src/fake_useragent/fake.py`.

## Verification
- New pytest suite in `tests/test_fix.py` covers: case-insensitive browser filtering, `pc` platform alias, combined filters, named properties, invalid type validation, and empty-data guard. All tests pass.
- Manual demo via `fixed_version.py` exercises the filtered scenarios without emitting fallback warnings.

## Impact
- Backward compatible: API surface unchanged; behavior is more permissive for common lowercase inputs and platform aliases.
- Performance impact is negligible (set-based casefold checks only).
- No new runtime dependencies.
