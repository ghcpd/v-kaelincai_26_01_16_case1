"""
Test suite for Issue #440 fix.

This module contains tests to verify that the bug fix correctly resolves
the issue where error messages were logged when using the .random property
with specific browser or platform parameters.
"""

import logging
import sys
from pathlib import Path

# Add src to path to import the fixed module
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest
from fake_useragent import UserAgent


class TestIssue440Fix:
    """Tests specifically for Issue #440 - Error messages with .random property."""

    def test_random_with_valid_browser_param(self, caplog):
        """Issue #440: Specifying valid browser parameter should not trigger error message."""
        caplog.set_level(logging.WARNING)
        
        ua = UserAgent(browsers=["Chrome"])
        result = ua.random
        
        # Should return a valid user agent string
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Should NOT log any warnings about "Error occurred during getting browser(s): random"
        error_logs = [record for record in caplog.records 
                     if "Error occurred during getting browser(s): random" in record.message]
        assert len(error_logs) == 0, "Should not log errors when valid parameters are used"

    def test_random_with_multiple_browsers(self, caplog):
        """Issue #440: Specifying multiple browsers should work without errors."""
        caplog.set_level(logging.WARNING)
        
        ua = UserAgent(browsers=["Chrome", "Firefox"])
        result = ua.random
        
        assert isinstance(result, str)
        assert len(result) > 0
        
        # No error messages about random
        error_logs = [record for record in caplog.records 
                     if "Error occurred during getting browser(s): random" in record.message]
        assert len(error_logs) == 0

    def test_random_with_valid_platform_param(self, caplog):
        """Issue #440: Specifying valid platform parameter should not trigger error message."""
        caplog.set_level(logging.WARNING)
        
        # Use valid platform values: "desktop", "mobile", or "tablet"
        ua = UserAgent(platforms=["desktop"])
        result = ua.random
        
        assert isinstance(result, str)
        assert len(result) > 0
        
        error_logs = [record for record in caplog.records 
                     if "Error occurred during getting browser(s): random" in record.message]
        assert len(error_logs) == 0

    def test_random_with_mobile_platform(self, caplog):
        """Issue #440: Mobile platform should work correctly."""
        caplog.set_level(logging.WARNING)
        
        ua = UserAgent(platforms=["mobile"])
        result = ua.random
        
        assert isinstance(result, str)
        assert len(result) > 0
        
        error_logs = [record for record in caplog.records 
                     if "Error occurred during getting browser(s): random" in record.message]
        assert len(error_logs) == 0

    def test_random_with_combined_params(self, caplog):
        """Issue #440: Combined browser and platform parameters should work."""
        caplog.set_level(logging.WARNING)
        
        ua = UserAgent(browsers=["Chrome"], platforms=["desktop"])
        result = ua.random
        
        assert isinstance(result, str)
        assert len(result) > 0
        
        error_logs = [record for record in caplog.records 
                     if "Error occurred during getting browser(s): random" in record.message]
        assert len(error_logs) == 0

    def test_random_without_params(self, caplog):
        """Baseline: UserAgent() with no parameters should work (always worked)."""
        caplog.set_level(logging.WARNING)
        
        ua = UserAgent()
        result = ua.random
        
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Should have no error messages
        assert len(caplog.records) == 0

    def test_invalid_platform_shows_helpful_warning(self, caplog):
        """Invalid platform should show a helpful warning and use fallback."""
        caplog.set_level(logging.WARNING)
        
        # 'pc' is invalid - valid values are "desktop", "mobile", "tablet"
        ua = UserAgent(platforms=["pc"])
        result = ua.random
        
        # Should still return a result (the fallback)
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Should have a helpful warning message (not the old generic error)
        warning_logs = [record for record in caplog.records if record.levelname == "WARNING"]
        assert len(warning_logs) > 0
        
        # The warning should mention the filters
        assert any("No user agents match" in record.message for record in warning_logs)

    def test_case_sensitive_browser_name(self, caplog):
        """Browser names are case-sensitive - lowercase 'chrome' won't match 'Chrome'."""
        caplog.set_level(logging.WARNING)
        
        # 'chrome' (lowercase) won't match 'Chrome' in the data
        ua = UserAgent(browsers=["chrome"])
        result = ua.random
        
        # Should return fallback
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Should have a warning about no matching user agents
        warning_logs = [record for record in caplog.records if record.levelname == "WARNING"]
        assert len(warning_logs) > 0


class TestBasicFunctionality:
    """Regression tests to ensure all basic functionality still works."""

    def test_basic_random(self):
        """Basic .random property should work."""
        ua = UserAgent()
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 50  # User agent strings are typically long

    def test_chrome_property(self):
        """Chrome property should return a Chrome user agent."""
        ua = UserAgent()
        result = ua.chrome
        assert isinstance(result, str)
        assert "Chrome" in result or "chrome" in result.lower()

    def test_firefox_property(self):
        """Firefox property should return a Firefox user agent."""
        ua = UserAgent()
        result = ua.firefox
        assert isinstance(result, str)

    def test_safari_property(self):
        """Safari property should return a Safari user agent."""
        ua = UserAgent()
        result = ua.safari
        assert isinstance(result, str)

    def test_edge_property(self):
        """Edge property should return an Edge user agent."""
        ua = UserAgent()
        result = ua.edge
        assert isinstance(result, str)

    def test_opera_property(self):
        """Opera property should return an Opera user agent."""
        ua = UserAgent()
        result = ua.opera
        assert isinstance(result, str)

    def test_multiple_random_calls(self):
        """Multiple calls to .random should work."""
        ua = UserAgent()
        results = [ua.random for _ in range(10)]
        
        # All should be strings
        assert all(isinstance(r, str) for r in results)
        
        # Should have some variety (not all identical)
        # Note: There's a small chance they could all be the same, but very unlikely
        unique_results = set(results)
        assert len(unique_results) >= 2, "Multiple random calls should produce some variety"

    def test_getBrowser_method(self):
        """getBrowser method should return BrowserUserAgentData dict."""
        ua = UserAgent()
        result = ua.getBrowser("random")
        
        assert isinstance(result, dict)
        assert "useragent" in result
        assert "browser" in result
        assert "os" in result
        assert isinstance(result["useragent"], str)

    def test_get_methods(self):
        """Get methods should return dict with user agent data."""
        ua = UserAgent()
        
        chrome_data = ua.getChrome
        assert isinstance(chrome_data, dict)
        assert "useragent" in chrome_data
        
        random_data = ua.getRandom
        assert isinstance(random_data, dict)
        assert "useragent" in random_data


class TestParameterHandling:
    """Tests for different parameter combinations."""

    def test_single_browser_string(self):
        """Single browser as string should work."""
        ua = UserAgent(browsers="Chrome")
        result = ua.random
        assert isinstance(result, str)

    def test_single_browser_list(self):
        """Single browser as list should work."""
        ua = UserAgent(browsers=["Chrome"])
        result = ua.random
        assert isinstance(result, str)

    def test_multiple_browsers(self):
        """Multiple browsers should work."""
        ua = UserAgent(browsers=["Chrome", "Firefox", "Safari"])
        result = ua.random
        assert isinstance(result, str)

    def test_os_filter(self):
        """OS filtering should work."""
        ua = UserAgent(os=["Windows"])
        result = ua.random
        assert isinstance(result, str)

    def test_min_version_filter(self):
        """Min version filtering should work."""
        ua = UserAgent(min_version=100.0)
        result = ua.random
        assert isinstance(result, str)

    def test_min_percentage_filter(self):
        """Min percentage filtering should work."""
        ua = UserAgent(min_percentage=0.5)
        result = ua.random
        assert isinstance(result, str)

    def test_combined_filters(self):
        """Multiple filters combined should work."""
        ua = UserAgent(
            browsers=["Chrome"],
            os=["Windows"],
            platforms=["desktop"],
            min_version=90.0
        )
        result = ua.random
        assert isinstance(result, str)


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_empty_browsers_list(self):
        """Empty browsers list should use default."""
        ua = UserAgent(browsers=[])
        result = ua.random
        assert isinstance(result, str)

    def test_safe_attrs_protection(self):
        """safe_attrs should protect certain attributes from being treated as browsers."""
        ua = UserAgent()
        
        # 'random' is in safe_attrs by default in the fixed version
        # It should return a random user agent, not try to look up a browser named 'random'
        result = ua.random
        assert isinstance(result, str)

    def test_fallback_is_used_when_no_matches(self):
        """Fallback should be used when filters match nothing."""
        # Use impossible combination
        ua = UserAgent(browsers=["NonexistentBrowser123"])
        result = ua.random
        
        # Should return the fallback
        assert isinstance(result, str)
        # The fallback contains "Edge"
        assert "Edge" in result or "edg" in result.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
