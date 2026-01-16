import logging
import sys

import pytest

sys.path.insert(0, "src")

from fake_useragent import UserAgent
from fake_useragent.errors import FakeUserAgentError
import fake_useragent.log as log


def _has_fallback(records: list[logging.LogRecord]) -> bool:
    return any("suppressed with fallback" in record.getMessage() for record in records)


@pytest.fixture(autouse=True)
def _configure_caplog(caplog):
    caplog.set_level(logging.WARNING, logger=log.logger.name)
    yield
    caplog.clear()


def test_browser_filter_case_insensitive(caplog):
    ua = UserAgent(browsers=["chrome"])
    result = ua.random

    assert isinstance(result, str) and result
    assert not _has_fallback(caplog.records)


def test_platform_alias_pc_no_warning(caplog):
    ua = UserAgent(platforms=["pc"])
    result = ua.random

    assert isinstance(result, str) and result
    assert not _has_fallback(caplog.records)


def test_combined_filters_no_warning(caplog):
    ua = UserAgent(browsers=["chrome"], platforms=["pc"])
    result = ua.random

    assert isinstance(result, str) and result
    assert not _has_fallback(caplog.records)


@pytest.mark.parametrize("attr", ["chrome", "firefox", "safari", "edge", "opera", "google"])
def test_named_properties(attr, caplog):
    ua = UserAgent()
    result = getattr(ua, attr)

    assert isinstance(result, str) and result
    assert not _has_fallback(caplog.records)


def test_platform_filter_case_insensitive(caplog):
    ua = UserAgent(platforms=["MOBILE"])
    result = ua.random

    assert isinstance(result, str) and result
    assert not _has_fallback(caplog.records)


def test_invalid_browsers_type_raises():
    with pytest.raises(TypeError):
        UserAgent(browsers=123)  # type: ignore[arg-type]


def test_invalid_platforms_type_raises():
    with pytest.raises(TypeError):
        UserAgent(platforms=123)  # type: ignore[arg-type]


def test_invalid_fallback_type_raises():
    with pytest.raises(TypeError):
        UserAgent(fallback=123)  # type: ignore[arg-type]


def test_empty_data_raises(monkeypatch):
    def _load_empty():
        return []

    monkeypatch.setattr("fake_useragent.fake.load", _load_empty)

    with pytest.raises(FakeUserAgentError):
        UserAgent()
