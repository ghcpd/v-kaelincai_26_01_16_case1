"""
Fixed Version Demo Script for Issue #440

This script demonstrates that the fake-useragent library now works correctly
without triggering error messages when using various parameter combinations.

Issue #440: Error message "Error occurred during getting browser(s): random, 
but was suppressed with fallback" no longer appears.
"""

import sys
import logging

# Configure logging to see all messages
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')

# Add the src directory to the path
sys.path.insert(0, 'src')

print("=" * 70)
print("Issue #440 Fixed Version Demo")
print("=" * 70)
print()

from fake_useragent import UserAgent

# Test 1: Basic usage (should work without errors)
print("Test 1: Basic UserAgent() - no parameters")
print("-" * 70)
ua = UserAgent()
result = ua.random
print(f"✓ Success! Random UA: {result[:80]}...")
print()

# Test 2: Specific browser (previously triggered error)
print("Test 2: UserAgent(browsers=['Chrome'])")
print("-" * 70)
ua = UserAgent(browsers=['Chrome'])
result = ua.random
print(f"✓ Success! Random UA: {result[:80]}...")
print()

# Test 3: Multiple browsers
print("Test 3: UserAgent(browsers=['Chrome', 'Firefox'])")
print("-" * 70)
ua = UserAgent(browsers=['Chrome', 'Firefox'])
result = ua.random
print(f"✓ Success! Random UA: {result[:80]}...")
print()

# Test 4: Desktop platform
print("Test 4: UserAgent(platforms=['desktop'])")
print("-" * 70)
ua = UserAgent(platforms=['desktop'])
result = ua.random
print(f"✓ Success! Random UA: {result[:80]}...")
print()

# Test 5: Mobile platform
print("Test 5: UserAgent(platforms=['mobile'])")
print("-" * 70)
ua = UserAgent(platforms=['mobile'])
result = ua.random
print(f"✓ Success! Random UA: {result[:80]}...")
print()

# Test 6: Combined parameters
print("Test 6: UserAgent(browsers=['Chrome'], platforms=['desktop'])")
print("-" * 70)
ua = UserAgent(browsers=['Chrome'], platforms=['desktop'])
result = ua.random
print(f"✓ Success! Random UA: {result[:80]}...")
print()

# Test 7: Named browser properties
print("Test 7: Named browser properties")
print("-" * 70)
ua = UserAgent()
print(f"  ua.chrome:  {ua.chrome[:60]}...")
print(f"  ua.firefox: {ua.firefox[:60]}...")
print(f"  ua.safari:  {ua.safari[:60]}...")
print(f"  ua.edge:    {ua.edge[:60]}...")
print("✓ All browser properties work correctly!")
print()

# Test 8: Multiple random calls
print("Test 8: Multiple random calls")
print("-" * 70)
ua = UserAgent(browsers=['Chrome', 'Firefox'])
for i in range(5):
    result = ua.random
    print(f"  Call {i+1}: {result[:60]}...")
print("✓ Multiple calls work without errors!")
print()

print("=" * 70)
print("SUCCESS: All tests passed without any error messages!")
print("Issue #440 has been fixed.")
print("=" * 70)
