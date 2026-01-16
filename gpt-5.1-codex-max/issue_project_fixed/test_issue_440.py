"""
Test script for Issue #440: Error occurred during getting browser(s): shape, 
but was suppressed with fallback.

This issue demonstrates that when trying to get a user agent for specific 
browser parameters, the library raises an error about 'shape' but then 
falls back to a default value.

The error message:
"Error occurred during getting browser(s): shape, but was suppressed with fallback."

Expected behavior: Should return a valid user agent without errors
Actual behavior: Shows error warning but still returns a user agent

Related GitHub Issue: https://github.com/fake-useragent/fake-useragent/issues/440
"""

import sys
import warnings

print("=" * 70)
print("Issue #440 Test: Error with browser parameter 'shape'")
print("=" * 70)
print(f"Python version: {sys.version}")
print()

# Add the src directory to the Python path
sys.path.insert(0, 'src')

print("Attempting to import and use fake_useragent...")
print()

try:
    from fake_useragent import UserAgent
    
    # Test 1: Basic usage (should work)
    print("Test 1: Basic UserAgent() - should work normally")
    print("-" * 70)
    ua = UserAgent()
    result = ua.random
    print(f"✓ Success! Random UA: {result[:80]}...")
    print()
    
    # Test 2: Try to reproduce the 'shape' error
    # Based on issue #440, the error occurs during initialization or getting browser
    print("Test 2: Checking for 'shape' error in various scenarios")
    print("-" * 70)
    
    # Capture warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        
        # Test different browser types
        browsers = ['chrome', 'firefox', 'safari', 'edge', 'opera']
        for browser in browsers:
            try:
                result = getattr(ua, browser)
                print(f"  {browser}: {result[:60]}...")
            except Exception as e:
                print(f"  {browser}: ERROR - {e}")
        
        # Check if any warnings were raised
        if w:
            print()
            print("⚠ Warnings detected:")
            for warning in w:
                print(f"  - {warning.message}")
    
    print()
    print("Test 3: Testing with specific parameters")
    print("-" * 70)
    
    # Try different initialization parameters that might trigger the bug
    test_params = [
        {},
        {'browsers': ['chrome']},
        {'browsers': ['chrome', 'firefox']},
        {'platforms': ['pc']},
        {'platforms': ['mobile']},
        {'browsers': ['chrome'], 'platforms': ['pc']},
    ]
    
    for params in test_params:
        try:
            ua_test = UserAgent(**params)
            result = ua_test.random
            print(f"  Params {params}: ✓ OK")
        except Exception as e:
            print(f"  Params {params}: ✗ ERROR - {type(e).__name__}: {e}")
    
    print()
    print("=" * 70)
    print("Issue #440 Test Summary:")
    print("If you see 'Error occurred during getting browser(s): shape' above,")
    print("then Issue #440 has been reproduced!")
    print("=" * 70)
    
except ImportError as e:
    print(f"✗ Import Error: {e}")
    print("Make sure the fake_useragent module is in the src/ directory")
    
except Exception as e:
    print(f"✗ Unexpected error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
