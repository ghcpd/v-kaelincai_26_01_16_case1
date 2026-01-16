"""
Fixed demo for Issue #440: No warning logs when filtering by browsers/platforms.
"""

import sys
import warnings
from pprint import pprint

# Add the src directory to the Python path
sys.path.insert(0, "src")

from fake_useragent import UserAgent

print("=" * 70)
print("fake-useragent Demo - Fixed Issue #440")
print("=" * 70)
print(f"Python version: {sys.version}\n")

print("Creating UserAgent instance (default)...")
ua = UserAgent()
print("✓ UserAgent created successfully!\n")

print("Getting a few random user agents:")
for i in range(3):
    print(f"  {i+1}. {ua.random[:100]}...")

print("\nTesting scenarios that previously triggered warnings:")
scenarios = [
    ("browsers=['chrome']", dict(browsers=["chrome"])),
    ("platforms=['pc']", dict(platforms=["pc"])),
    ("browsers=['chrome'], platforms=['pc']", dict(browsers=["chrome"], platforms=["pc"])),
]

for label, params in scenarios:
    print("-" * 70)
    print(f"Scenario: {label}")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        ua_test = UserAgent(**params)
        result = ua_test.random
        print(f"  ✓ Result: {result[:100]}...")
        if caught:
            print("  ⚠ Unexpected warnings:")
            for w in caught:
                print(f"    - {w.message}")
        else:
            print("  ✅ No warnings emitted")

print("\nInspecting a full data entry (getRandom):")
pprint(ua.getRandom)

print("\n" + "=" * 70)
print("Demo complete. If no warnings above, Issue #440 is fixed.")
print("=" * 70)
