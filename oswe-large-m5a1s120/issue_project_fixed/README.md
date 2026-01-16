# 🛠️ fake-useragent — Fix for Issue #440

This is a **fixed** copy of `fake-useragent` addressing [Issue #440](https://github.com/fake-useragent/fake-useragent/issues/440):
> *"Error occurred during getting browser(s): random, but was suppressed with fallback"* when specifying `browsers` or `platforms`.

✅ **Key outcomes**
- No warning/error logs for **valid** filter combinations (e.g., `browsers=['chrome']`, `platforms=['pc']`).
- Case-insensitive, alias-aware filtering (e.g., `"chrome"` matches `Chrome Mobile`).
- Safe attribute handling (`shape`) no longer triggers browser lookups.
- Comprehensive pytest suite (17 tests) guards regressions.

---

## 🚀 Quick Start

```bash
cd oswe-large-m5a1s120/issue_project_fixed
python fixed_version.py        # ✨ Demo, should show ✅ No warnings emitted
pytest -v                      # ✅ 17 passed
```

> 💡 No installation needed. The demo and tests prepend `src/` to `sys.path` for local usage.

---

## 📦 Project Layout

```
issue_project_fixed/
├── src/fake_useragent/
│   ├── fake.py            # 🔧 Fixed core logic
│   ├── utils.py           # 🔠 Normalization helpers & data loader
│   ├── errors.py, log.py, get_version.py, py.typed
│   └── data/browsers.jsonl
├── tests/
│   └── test_fix.py        # ✅ Regression & edge case coverage
├── fixed_version.py       # 🧪 Demo script
├── README.md              # 📘 This file
└── SOLUTION.md            # 🧩 Detailed fix rationale
```

---

## 💡 What Changed (vs. original)

| Area | Original Behavior | Fixed Behavior |
|------|-------------------|----------------|
| Browser filtering | Case-sensitive; `['chrome']` **empties** dataset | Case-insensitive, prefix-aware; `"chrome"` matches `Chrome` & `Chrome Mobile` |
| Platform filtering | `platforms=['pc']` → no matches | Alias map (`pc`→`desktop`, `phone`→`mobile`, etc.) |
| Warnings | Empty results → `WARNING` log + fallback | Empty results → `DEBUG` log + fallback (no noise for valid inputs) |
| `safe_attrs` | `__getattr__` used `super(UserAgent, self)`; could misbehave | Uses `super().__getattribute__`; raises `AttributeError` cleanly |
| Input validation | Elements not validated | `_ensure_iterable` enforces `str` elements; clearer `TypeError` |

---

## 📚 Usage Snippets

```python
from fake_useragent import UserAgent

ua = UserAgent(browsers=["chrome"], platforms=["pc"])  # ✅ no warnings
print(ua.random)

ua_mobile = UserAgent(platforms=["phone"])              # alias → mobile
data = ua_mobile.getRandom                               # full dict
print(data["type"], data["browser"], data["os"])

# Safe attributes behave like normal attributes
try:
    _ = ua.shape
except AttributeError:
    print("shape is treated as a safe attr (no browser lookup)")
```

---

## 🧪 Testing

- **Run all tests**: `pytest -v`
- **What’s covered**:
  - Issue #440 regressions (browsers/platforms params)
  - Case-insensitive family matching (Chrome/Firefox)
  - Platform/OS alias mapping (`pc`, `phone`, `mac`)
  - Safe attribute handling (`shape`)
  - Input validation (TypeErrors for non-str elements)
  - Fallback behavior without warnings

---

## 🔍 Notes

- Data loading uses `importlib.resources.files("fake_useragent.data")`; `data/` is included as a namespace package (an `__init__.py` is provided for robustness).
- No new dependencies introduced.
- Python ≥3.10 supported (uses `importlib.resources`).

---

## 📄 License

Inherited from the original project (see `LICENSE`).
