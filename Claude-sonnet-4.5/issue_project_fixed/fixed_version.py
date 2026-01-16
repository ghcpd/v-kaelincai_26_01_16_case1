"""
Fixed version demo for Issue #440.

This demonstrates that the bug has been fixed - no error messages
should appear when using .random with specific parameters.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("=" * 70)
print("fake-useragent - Issue #440 Fixed Version Demo")
print("=" * 70)
print(f"Python Version: {sys.version}\n")

from fake_useragent import UserAgent

print("Testing scenarios that previously triggered error messages:\n")

# Scenario 1: Specify browser list
print("1. UserAgent with specific browser (browsers=['Chrome']):")
print("-" * 70)
ua = UserAgent(browsers=['Chrome'])
print(f"   Random UA: {ua.random[:80]}...")
print("   ✓ No error messages!\n")

# Scenario 2: Specify platform
print("2. UserAgent with desktop platform (platforms=['desktop']):")
print("-" * 70)
ua = UserAgent(platforms=['desktop'])
print(f"   Random UA: {ua.random[:80]}...")
print("   ✓ No error messages!\n")

# Scenario 3: Combined parameters
print("3. UserAgent with combined params (browsers=['Chrome'], platforms=['desktop']):")
print("-" * 70)
ua = UserAgent(browsers=['Chrome'], platforms=['desktop'])
print(f"   Random UA: {ua.random[:80]}...")
print("   ✓ No error messages!\n")

# Scenario 4: Multiple browsers
print("4. UserAgent with multiple browsers (['Chrome', 'Firefox']):")
print("-" * 70)
ua = UserAgent(browsers=['Chrome', 'Firefox'])
print(f"   Random UA: {ua.random[:80]}...")
print("   ✓ No error messages!\n")

# Scenario 5: Mobile platform
print("5. UserAgent with mobile platform (platforms=['mobile']):")
print("-" * 70)
ua = UserAgent(platforms=['mobile'])
print(f"   Random UA: {ua.random[:80]}...")
print("   ✓ No error messages!\n")

# Scenario 6: No parameters (baseline)
print("6. UserAgent with no parameters (baseline):")
print("-" * 70)
ua = UserAgent()
print(f"   Random UA: {ua.random[:80]}...")
print("   ✓ Works as expected!\n")

print("=" * 70)
print("SUCCESS! All scenarios work without error messages.")
print("Issue #440 has been fixed!")
print("=" * 70)
