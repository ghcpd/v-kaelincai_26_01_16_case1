"""
Tests verifying the fix for Issue #440.

Issue #440: Error message "Error occurred during getting browser(s): random, 
but was suppressed with fallback" appears when calling ua.random after 
creating a UserAgent with specific parameters.

These tests verify that:
1. The error messages no longer appear
2. All functionality works correctly
3. The fix doesn't break backward compatibility
"""

import logging
import sys
import pytest

# Add the src directory to the path for imports
sys.path.insert(0, "src")

from fake_useragent import UserAgent, FakeUserAgent


class TestIssue440Fix:
    """Tests specifically for Issue #440 fix verification."""

    def test_no_error_with_browser_param(self, caplog):
        """Issue #440: Specifying browser parameter should not trigger error message."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(browsers=["Chrome"])
            result = ua.random
            
        # Verify we got a valid user agent string
        assert isinstance(result, str)
        assert len(result) > 0
        assert "Mozilla" in result or "AppleWebKit" in result
        
        # Verify no warning messages were logged
        assert "Error occurred during getting browser(s)" not in caplog.text
        assert "suppressed with fallback" not in caplog.text

    def test_no_error_with_platform_param(self, caplog):
        """Issue #440: Specifying platform parameter should not trigger error message."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(platforms=["desktop"])
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Verify no warning messages
        assert "Error occurred during getting browser(s)" not in caplog.text
        assert "suppressed with fallback" not in caplog.text

    def test_no_error_with_combined_params(self, caplog):
        """Issue #440: Combined browser and platform parameters should not trigger error."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(browsers=["Chrome"], platforms=["desktop"])
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Verify no warning messages
        assert "Error occurred during getting browser(s)" not in caplog.text

    def test_no_error_with_multiple_browsers(self, caplog):
        """Issue #440: Multiple browser selection should not trigger error."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(browsers=["Chrome", "Firefox", "Safari"])
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Verify no warning messages
        assert "Error occurred during getting browser(s)" not in caplog.text

    def test_no_error_with_mobile_platform(self, caplog):
        """Issue #440: Mobile platform should not trigger error."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(platforms=["mobile"])
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Verify no warning messages
        assert "Error occurred during getting browser(s)" not in caplog.text

    def test_no_error_calling_random_multiple_times(self, caplog):
        """Issue #440: Multiple calls to random should not trigger errors."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(browsers=["Chrome"])
            
            # Call random multiple times
            for _ in range(10):
                result = ua.random
                assert isinstance(result, str)
                assert len(result) > 0
                
        # Verify no warning messages
        assert "Error occurred during getting browser(s)" not in caplog.text


class TestBasicFunctionality:
    """Tests for basic UserAgent functionality."""

    def test_default_user_agent_creation(self):
        """Test creating UserAgent with no parameters."""
        ua = UserAgent()
        assert ua is not None
        assert isinstance(ua, FakeUserAgent)

    def test_random_returns_string(self):
        """Test that random property returns a string."""
        ua = UserAgent()
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0

    def test_chrome_property(self):
        """Test Chrome user agent property."""
        ua = UserAgent()
        result = ua.chrome
        assert isinstance(result, str)
        assert len(result) > 0

    def test_firefox_property(self):
        """Test Firefox user agent property."""
        ua = UserAgent()
        result = ua.firefox
        assert isinstance(result, str)
        assert len(result) > 0

    def test_safari_property(self):
        """Test Safari user agent property."""
        ua = UserAgent()
        result = ua.safari
        assert isinstance(result, str)
        assert len(result) > 0

    def test_edge_property(self):
        """Test Edge user agent property."""
        ua = UserAgent()
        result = ua.edge
        assert isinstance(result, str)
        assert len(result) > 0

    def test_opera_property(self):
        """Test Opera user agent property."""
        ua = UserAgent()
        result = ua.opera
        assert isinstance(result, str)
        assert len(result) > 0


class TestParameterizedUserAgent:
    """Tests for UserAgent with various parameter combinations."""

    @pytest.mark.parametrize("browsers", [
        ["Chrome"],
        ["Firefox"],
        ["Safari"],
        ["Chrome", "Firefox"],
        ["Chrome", "Firefox", "Safari"],
        ["Chrome Mobile"],
        ["Mobile Safari"],
    ])
    def test_browser_parameter_variations(self, browsers, caplog):
        """Test various browser parameter combinations."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(browsers=browsers)
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        assert "Error occurred during getting browser(s)" not in caplog.text

    @pytest.mark.parametrize("platforms", [
        ["desktop"],
        ["mobile"],
        ["tablet"],
        ["desktop", "mobile"],
        ["desktop", "mobile", "tablet"],
    ])
    def test_platform_parameter_variations(self, platforms, caplog):
        """Test various platform parameter combinations."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(platforms=platforms)
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        assert "Error occurred during getting browser(s)" not in caplog.text

    @pytest.mark.parametrize("os_list", [
        ["Windows"],
        ["Linux"],
        ["Mac OS X"],
        ["Android"],
        ["iOS"],
        ["Windows", "Mac OS X"],
    ])
    def test_os_parameter_variations(self, os_list, caplog):
        """Test various OS parameter combinations."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent(os=os_list)
            result = ua.random
            
        assert isinstance(result, str)
        assert len(result) > 0
        assert "Error occurred during getting browser(s)" not in caplog.text


class TestGetBrowserMethods:
    """Tests for getBrowser and related methods."""

    def test_get_browser_random(self, caplog):
        """Test getBrowser with None (random selection)."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent()
            result = ua.getBrowser(None)
            
        assert isinstance(result, dict)
        assert "useragent" in result
        assert "browser" in result
        assert "Error occurred during getting browser(s)" not in caplog.text

    def test_get_random_property(self, caplog):
        """Test getRandom property."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent()
            result = ua.getRandom
            
        assert isinstance(result, dict)
        assert "useragent" in result
        assert "Error occurred during getting browser(s)" not in caplog.text

    def test_get_chrome_property(self, caplog):
        """Test getChrome property."""
        with caplog.at_level(logging.WARNING):
            ua = UserAgent()
            result = ua.getChrome
            
        assert isinstance(result, dict)
        assert "useragent" in result
        assert "Error occurred during getting browser(s)" not in caplog.text


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_empty_browser_list_uses_default(self):
        """Test that None browsers uses default list."""
        ua = UserAgent(browsers=None)
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0

    def test_empty_platform_list_uses_default(self):
        """Test that None platforms uses default list."""
        ua = UserAgent(platforms=None)
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0

    def test_single_browser_as_string(self):
        """Test passing single browser as string."""
        ua = UserAgent(browsers="Chrome")
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0

    def test_single_platform_as_string(self):
        """Test passing single platform as string."""
        ua = UserAgent(platforms="desktop")
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0

    def test_custom_fallback(self):
        """Test custom fallback user agent."""
        custom_fallback = "Custom/Fallback User Agent"
        ua = UserAgent(fallback=custom_fallback)
        assert ua.fallback == custom_fallback

    def test_min_version_filter(self):
        """Test minimum version filter."""
        ua = UserAgent(min_version=100.0)
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0

    def test_min_percentage_filter(self):
        """Test minimum percentage filter."""
        ua = UserAgent(min_percentage=0.01)
        result = ua.random
        assert isinstance(result, str)
        assert len(result) > 0


class TestBackwardCompatibility:
    """Tests ensuring backward compatibility."""

    def test_dict_style_access(self):
        """Test dictionary-style access to user agents."""
        ua = UserAgent()
        # This should work without errors
        result = ua["chrome"]
        assert isinstance(result, str)

    def test_attribute_style_access(self):
        """Test attribute-style access to user agents."""
        ua = UserAgent()
        result = ua.chrome
        assert isinstance(result, str)

    def test_ff_alias(self):
        """Test 'ff' alias for Firefox."""
        ua = UserAgent()
        result = ua.ff
        assert isinstance(result, str)
        assert len(result) > 0

    def test_googlechrome_alias(self):
        """Test 'googlechrome' alias for Chrome."""
        ua = UserAgent()
        result = ua.googlechrome
        assert isinstance(result, str)
        assert len(result) > 0

    def test_fake_user_agent_alias(self):
        """Test FakeUserAgent is an alias for UserAgent."""
        ua1 = UserAgent()
        ua2 = FakeUserAgent()
        assert type(ua1) == type(ua2)


class TestSafeAttrs:
    """Tests for safe_attrs functionality."""

    def test_shape_is_safe_attr_by_default(self):
        """Test that 'shape' is a safe attribute by default."""
        ua = UserAgent()
        assert "shape" in ua.safe_attrs

    def test_random_is_safe_attr_by_default(self):
        """Test that 'random' is a safe attribute by default (Issue #440 fix)."""
        ua = UserAgent()
        assert "random" in ua.safe_attrs

    def test_custom_safe_attrs(self):
        """Test custom safe_attrs."""
        ua = UserAgent(safe_attrs=["custom_attr", "shape", "random"])
        assert "custom_attr" in ua.safe_attrs
        assert "shape" in ua.safe_attrs
        assert "random" in ua.safe_attrs


class TestTypeValidation:
    """Tests for type validation."""

    def test_fallback_must_be_string(self):
        """Test that fallback must be a string."""
        with pytest.raises(TypeError):
            UserAgent(fallback=123)

    def test_safe_attrs_must_be_strings(self):
        """Test that safe_attrs must contain strings."""
        with pytest.raises(TypeError):
            UserAgent(safe_attrs=[123, "valid"])
