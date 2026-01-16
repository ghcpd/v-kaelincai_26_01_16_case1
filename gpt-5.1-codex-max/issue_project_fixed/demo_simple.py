"""
Simple demo for Issue #440: 'shape' error during browser selection

This demonstrates the most basic reproduction of the issue.
"""

import sys
sys.path.insert(0, 'src')

print("=" * 60)
print("fake-useragent Demo - Issue #440")
print("=" * 60)
print(f"Python Version: {sys.version}\n")

print("Creating UserAgent instance...")
try:
    from fake_useragent import UserAgent
    
    ua = UserAgent()
    print("✓ UserAgent created successfully!\n")
    
    print("Getting random user agents:")
    print("-" * 60)
    
    # Try to get 5 random user agents
    for i in range(5):
        agent = ua.random
        print(f"{i+1}. {agent}")
    
    print("\n" + "=" * 60)
    print("If you see any 'Error occurred during getting browser(s): shape'")
    print("warning above, Issue #440 has been reproduced!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
