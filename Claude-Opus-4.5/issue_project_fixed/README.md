# fake-useragent - Issue #440 Fix

This is a fixed version of the `fake-useragent` library that resolves Issue #440.

## 🐛 Issue #440

**Problem**: When creating a `UserAgent` instance with specific parameters (such as specifying browsers or platforms) and calling the `.random` property, it triggered error warning messages:

```
Error occurred during getting browser(s): random, but was suppressed with fallback.
```

**Status**: ✅ **FIXED**

## 📦 Installation

This is a local fix. Simply ensure the `src/` directory is in your Python path:

```python
import sys
sys.path.insert(0, 'src')

from fake_useragent import UserAgent
```

## 🚀 Quick Start

```python
import sys
sys.path.insert(0, 'src')

from fake_useragent import UserAgent

# Basic usage - works perfectly
ua = UserAgent()
print(ua.random)

# Specific browsers - no more error messages!
ua = UserAgent(browsers=['Chrome', 'Firefox'])
print(ua.random)

# Specific platforms - no more error messages!
ua = UserAgent(platforms=['desktop'])
print(ua.random)

# Combined parameters - no more error messages!
ua = UserAgent(browsers=['Chrome'], platforms=['mobile'])
print(ua.random)

# Named browser properties
print(ua.chrome)
print(ua.firefox)
print(ua.safari)
print(ua.edge)
```

## 📝 Usage Examples

### Basic Usage

```python
from fake_useragent import UserAgent

ua = UserAgent()

# Get a random user agent
print(ua.random)

# Get specific browser user agents
print(ua.chrome)
print(ua.firefox)
print(ua.safari)
print(ua.edge)
print(ua.opera)
```

### With Filters

```python
# Filter by browser
ua = UserAgent(browsers=['Chrome', 'Firefox'])

# Filter by platform
ua = UserAgent(platforms=['desktop'])  # 'desktop', 'mobile', or 'tablet'

# Filter by OS
ua = UserAgent(os=['Windows', 'Mac OS X'])

# Filter by minimum browser version
ua = UserAgent(min_version=100.0)

# Combine filters
ua = UserAgent(
    browsers=['Chrome'],
    platforms=['desktop'],
    os=['Windows'],
    min_version=100.0
)
```

### Getting Full Data

```python
ua = UserAgent()

# Get user agent with metadata
data = ua.getRandom
print(data['useragent'])
print(data['browser'])
print(data['os'])
print(data['type'])  # desktop, mobile, tablet
```

## 🧪 Running Tests

To run the test suite:

```bash
cd issue_project_fixed
pytest tests/ -v
```

To run with coverage:

```bash
pytest tests/ -v --cov=src/fake_useragent
```

## 📁 Project Structure

```
issue_project_fixed/
├── src/
│   └── fake_useragent/
│       ├── __init__.py
│       ├── fake.py          # Core class with fix
│       ├── utils.py
│       ├── errors.py
│       ├── log.py
│       ├── get_version.py
│       ├── py.typed
│       └── data/
│           └── browsers.jsonl
├── tests/
│   ├── __init__.py
│   └── test_fix.py          # Comprehensive tests
├── fixed_version.py         # Demo script
├── README.md                # This file
└── SOLUTION.md              # Detailed fix explanation
```

## 🔧 Differences from Original

1. **Fixed**: `ua.random` no longer triggers error warnings
2. **Fixed**: Specifying `browsers` parameter no longer causes issues
3. **Fixed**: Specifying `platforms` parameter no longer causes issues
4. **Improved**: Added `"random"` to default `safe_attrs`
5. **Improved**: Better handling of reserved attribute names

## 📚 API Reference

### UserAgent Class

```python
UserAgent(
    browsers=None,          # List of browser names to include
    os=None,                # List of operating systems to include
    min_version=0.0,        # Minimum browser version
    min_percentage=0.0,     # Minimum usage percentage
    platforms=None,         # List of platforms: 'desktop', 'mobile', 'tablet'
    fallback="...",         # Fallback user agent string
    safe_attrs=None         # Attributes to exclude from browser lookup
)
```

### Properties

- `ua.random` - Random user agent from allowed browsers
- `ua.chrome` - Random Chrome user agent
- `ua.firefox` - Random Firefox user agent
- `ua.safari` - Random Safari user agent
- `ua.edge` - Random Edge user agent
- `ua.opera` - Random Opera user agent
- `ua.ff` - Alias for firefox
- `ua.googlechrome` - Alias for chrome

### Methods

- `ua.getBrowser(name)` - Get browser data with metadata
- `ua.getRandom` - Get random browser data with metadata
- `ua.getChrome` - Get Chrome data with metadata
- etc.

## 📄 License

Same as the original fake-useragent library.
