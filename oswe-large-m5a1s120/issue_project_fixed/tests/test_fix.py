"""Regression tests for fake-useragent Issue #440.

These tests verify that specifying browsers/platforms no longer produces warning logs
and that filtering remains functional and case-insensitive.
"""

import logging
import os
import sys
from typing import Generator

import pytest

# Ensure local src is importable without installing the package
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_ROOT = os.path.join(PROJECT_ROOT, "src")
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

from fake_useragent import UserAgent  # noqa: E402


@pytest.fixture
def ua() -> Generator[UserAgent, None, None]:
    yield UserAgent()


def _assert_no_warning(caplog: pytest.LogCaptureFixture) -> None:
    warnings = [rec for rec in caplog.records if rec.levelno >= logging.WARNING]
    assert warnings == [], f"Unexpected warnings: {[w.message for w in warnings]}"


# ----------------- Core regression for Issue #440 -----------------


def test_no_warning_with_browser_param(caplog: pytest.LogCaptureFixture) -> None:
    """Issue #440: Specifying browser parameter should not trigger warning messages."""

    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(browsers=["chrome"])
    result = ua.random
    assert isinstance(result, str)
    assert result  # non-empty
    _assert_no_warning(caplog)


def test_no_warning_with_platform_pc(caplog: pytest.LogCaptureFixture) -> None:
    """Issue #440: Specifying platform alias ('pc' -> desktop) should not warn."""

    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(platforms=["pc"])
    result = ua.random
    assert isinstance(result, str)
    assert result
    _assert_no_warning(caplog)


@pytest.mark.parametrize(
    "params",
    [
        {"browsers": ["chrome"], "platforms": ["pc"]},
        {"browsers": ["chrome", "firefox"]},
        {"platforms": ["mobile"]},
        {"browsers": ["FiReFoX"]},  # case-insensitive
    ],
)
def test_combined_params_no_warning(
    caplog: pytest.LogCaptureFixture, params: dict
) -> None:
    """All valid parameter combinations should work without warnings."""

    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(**params)
    result = ua.random
    assert isinstance(result, str)
    assert result
    _assert_no_warning(caplog)


# ----------------- Functional sanity checks -----------------


def test_chrome_property_returns_string(ua: UserAgent) -> None:
    s = ua.chrome
    assert isinstance(s, str)
    assert "Mozilla" in s or "Chrome" in s


def test_firefox_property_returns_string(ua: UserAgent) -> None:
    s = ua.firefox
    assert isinstance(s, str)
    assert "Firefox" in s or "Gecko" in s


def test_random_dict_accessor() -> None:
    ua = UserAgent()
    data = ua.getRandom
    assert isinstance(data, dict)
    assert "useragent" in data


def test_prefix_matching_chrome_family(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(browsers=["chrome"])
    data = ua.getChrome
    assert data["browser"].lower().startswith("chrome")
    _assert_no_warning(caplog)


# ----------------- Edge cases & validation -----------------


def test_safe_attr_shape_raises_attribute_error(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent()
    with pytest.raises(AttributeError):
        _ = ua.shape  # IDE probing should not hit browser lookup
    _assert_no_warning(caplog)


def test_invalid_browser_element_type() -> None:
    with pytest.raises(TypeError):
        UserAgent(browsers=[123])  # type: ignore[list-item]


def test_invalid_platform_element_type() -> None:
    with pytest.raises(TypeError):
        UserAgent(platforms=[{"pc"}])  # type: ignore[list-item]


def test_empty_browser_list_falls_back_without_warning(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(browsers=[])
    data = ua.getRandom
    # Fallback still returns a dict with expected keys
    assert data["useragent"]
    _assert_no_warning(caplog)


def test_high_min_version_triggers_fallback_without_warning(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(min_version=10_000.0)
    data = ua.getRandom
    # Min version filter will likely yield no matches; ensure fallback used
    assert data["useragent"] == ua.fallback
    _assert_no_warning(caplog)


def test_platform_alias_phone_maps_to_mobile(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(platforms=["phone"])
    data = ua.getRandom
    assert data["type"] == "mobile"
    _assert_no_warning(caplog)


def test_os_alias_mac(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger="fake_useragent")
    ua = UserAgent(os=["mac"])  # alias for Mac OS X
    data = ua.getRandom
    assert data["os"] in {"Mac OS X", "MacOS", "macOS", "mac os x"}
    _assert_no_warning(caplog)
