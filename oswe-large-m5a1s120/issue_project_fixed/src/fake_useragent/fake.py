"""Fake User Agent retriever with robust filtering and clean logging (Issue #440 fix)."""

import random
from collections.abc import Iterable
from typing import Any, Optional, Union

from fake_useragent.log import logger
from fake_useragent.utils import (
    BrowserUserAgentData,
    expand_with_synonyms,
    load,
    normalize_iterable,
    normalize_token,
)


def _ensure_iterable(
    *, default: Iterable[str], **kwarg: Optional[Iterable[str]]
) -> list[str]:
    """Ensure the given value is an Iterable of strings and convert it to a list.

    Args:
        default (Iterable[str]): Default iterable to use if value is `None`.
        **kwarg (Optional[Iterable[str]]): A single keyword argument containing the value to check
            and convert.

    Raises:
        ValueError: If more than one keyword argument is provided.
        TypeError: If the value is not None, not a str, and not iterable of str.

    Returns:
        list[str]: A list containing the items from the iterable.
    """

    if len(kwarg) != 1:
        raise ValueError(
            f"ensure_iterable expects exactly one keyword argument but got {len(kwarg)}."
        )

    param_name, value = next(iter(kwarg.items()))

    if value is None:
        result = list(default)
    elif isinstance(value, str):
        result = [value]
    else:
        try:
            result = list(value)  # type: ignore[arg-type]
        except TypeError as te:
            raise TypeError(
                f"'{param_name}' must be an iterable of str, a single str, or None but got "
                f"{type(value).__name__}."
            ) from te

    # Validate element types to provide clearer errors for edge cases
    for idx, item in enumerate(result):
        if not isinstance(item, str):
            raise TypeError(
                f"All elements of '{param_name}' must be str, but index {idx} is "
                f"{type(item).__name__}."
            )
    return result


def _ensure_float(value: Any) -> float:
    """Ensure the given value is a float.

    Args:
        value (Any): The value to check and convert.

    Raises:
        ValueError: If the value is not convertible to float.

    Returns:
        float: The float value.
    """

    try:
        return float(value)
    except (TypeError, ValueError) as ve:
        msg = f"Value must be convertible to float but got {value!r}."
        raise ValueError(msg) from ve


def _is_magic_name(attribute_name: str) -> bool:
    """Judge whether the given attribute name is the name of a magic method (e.g. __iter__)."""

    magic_min_length = 2 * len("__") + 1
    return (
        len(attribute_name) >= magic_min_length
        and attribute_name.isascii()
        and attribute_name.startswith("__")
        and attribute_name.endswith("__")
    )


# Normalized synonym mappings (keys/values are already normalized via normalize_token)
_PLATFORM_ALIASES: dict[str, str] = {
    "pc": "desktop",
    "computer": "desktop",
    "laptop": "desktop",
    "notebook": "desktop",
    "workstation": "desktop",
    "phone": "mobile",
    "handset": "mobile",
    "smartphone": "mobile",
    "cell": "mobile",
    "mobilephone": "mobile",
    "tablet": "tablet",
    "pad": "tablet",
}

_OS_ALIASES: dict[str, str] = {
    "mac": "macosx",
    "macos": "macosx",
    "osx": "macosx",
    "macosx": "macosx",
    "win": "windows",
    "windows": "windows",
    "linux": "linux",
    "ubuntu": "ubuntu",
    "chromeos": "chromeos",
    "android": "android",
    "ios": "ios",
}

# Browser aliases intentionally minimal; prefix matching covers most “family” names (chrome -> chromemobile)
_BROWSER_ALIASES: dict[str, str] = {
    "ff": "firefox",
    "googlechrome": "chrome",
    "msedge": "edge",
    "edgechromium": "edge",
    "duckduckgo": "duckduckgomobile",
    "amazon": "amazonsilk",
    "silk": "amazonsilk",
    "samsung": "samsunginternet",
    "miui": "miuibrowser",
    "yandex": "yandexbrowser",
}


class FakeUserAgent:
    """Fake User Agent retriever.

    Args:
        browsers (Optional[Iterable[str]], optional): If given, will only ever return user agents
            from these browsers. If None, defaults to a curated list. Case-insensitive and
            alias-aware (e.g., "chrome" matches "Chrome Mobile").
        os (Optional[Iterable[str]], optional): If given, will only ever return user agents from
            these operating systems. If None, defaults to a curated list. Case-insensitive and
            alias-aware (e.g., "mac" matches "Mac OS X").
        min_version (float, optional): Will only ever return user agents with versions greater than
            this one. Defaults to 0.0.
        min_percentage (float, optional): Filter user agents based on usage percentage.
            Defaults to 0.0.
        platforms (Optional[Iterable[str]], optional): If given, will only return the user-agents with
            the provided platform type. If None, defaults to ["desktop", "mobile", "tablet"].
            Alias-aware (e.g., "pc" maps to "desktop").
        fallback (str, optional): User agent to use if there are any issues retrieving a user agent.
            Defaults to a modern Edge UA string.
        safe_attrs (Optional[Iterable[str]], optional): Attributes that should NOT be interpreted as
            browser names when accessed via attribute lookup (to avoid IDE/REPL probing causing
            lookups). If None, defaults to ["shape"].

    Raises:
        TypeError: If `fallback` isn't a `str` or `safe_attrs` contains non-`str` values.
    """

    def __init__(
        self,
        browsers: Optional[Iterable[str]] = None,
        os: Optional[Iterable[str]] = None,
        min_version: float = 0.0,
        min_percentage: float = 0.0,
        platforms: Optional[Iterable[str]] = None,
        fallback: str = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0"
        ),
        safe_attrs: Optional[Iterable[str]] = None,
    ):
        # Initialize filters with validation
        self.browsers = _ensure_iterable(
            browsers=browsers,
            default=[
                "Google",
                "Chrome",
                "Firefox",
                "Edge",
                "Opera",
                "Safari",
                "Android",
                "Yandex Browser",
                "Samsung Internet",
                "Opera Mobile",
                "Mobile Safari",
                "Firefox Mobile",
                "Firefox iOS",
                "Chrome Mobile",
                "Chrome Mobile iOS",
                "Mobile Safari UI/WKWebView",
                "Edge Mobile",
                "DuckDuckGo Mobile",
                "MiuiBrowser",
                "Whale",
                "Twitter",
                "Facebook",
                "Amazon Silk",
            ],
        )

        self.os = _ensure_iterable(
            os=os,
            default=[
                "Windows",
                "Linux",
                "Ubuntu",
                "Chrome OS",
                "Mac OS X",
                "Android",
                "iOS",
            ],
        )
        self.min_percentage = _ensure_float(min_percentage)
        self.min_version = _ensure_float(min_version)

        self.platforms = _ensure_iterable(
            platforms=platforms, default=["desktop", "mobile", "tablet"]
        )

        if not isinstance(fallback, str):
            msg = f"fallback must be a str but got {type(fallback).__name__}."
            raise TypeError(msg)
        self.fallback = fallback

        if safe_attrs is None:
            safe_attrs = ["shape"]
        safe_attrs_list = _ensure_iterable(safe_attrs=safe_attrs, default=set())
        str_safe_attrs = [isinstance(attr, str) for attr in safe_attrs_list]
        if not all(str_safe_attrs):
            bad_indices = [
                idx for idx, is_str in enumerate(str_safe_attrs) if not is_str
            ]
            msg = f"safe_attrs must be an iterable of str but indices {bad_indices} are not."
            raise TypeError(msg)
        self.safe_attrs = set(safe_attrs_list)

        # Load data once
        self.data_browsers: list[BrowserUserAgentData] = load()

        # Precompute normalized datasets for efficient, case-insensitive filtering
        self._available_browsers_norm = {
            normalize_token(entry["browser"])
            for entry in self.data_browsers
            if entry.get("browser") is not None
        }
        self._available_os_norm = {
            normalize_token(entry["os"])
            for entry in self.data_browsers
            if entry.get("os") is not None
        }
        self._available_types_norm = {
            normalize_token(entry["type"])
            for entry in self.data_browsers
            if entry.get("type") is not None
        }

        # Normalize user-supplied filters once
        self._normalized_browser_filters = self._normalize_browser_filters(self.browsers)
        self._normalized_os_filters = self._normalize_os_filters(self.os)
        self._normalized_platform_filters = self._normalize_platform_filters(
            self.platforms
        )

    # ----------------- Normalization helpers -----------------

    @staticmethod
    def _apply_aliases(values: set[str], aliases: dict[str, str]) -> set[str]:
        return expand_with_synonyms(values, aliases)

    def _normalize_browser_filters(self, browsers: Iterable[str]) -> set[str]:
        normalized = normalize_iterable(browsers)
        normalized = self._apply_aliases(normalized, _BROWSER_ALIASES)
        return normalized

    def _normalize_os_filters(self, os_filters: Iterable[str]) -> set[str]:
        normalized = normalize_iterable(os_filters)
        normalized = self._apply_aliases(normalized, _OS_ALIASES)
        return normalized

    def _normalize_platform_filters(self, platforms: Iterable[str]) -> set[str]:
        normalized = normalize_iterable(platforms)
        normalized = self._apply_aliases(normalized, _PLATFORM_ALIASES)
        return normalized

    # ----------------- Filtering core -----------------

    @staticmethod
    def _matches_token(candidate_token: str, desired_tokens: set[str]) -> bool:
        """Return True if the candidate matches any desired token (case/space-insensitive).

        Matching is performed on normalized tokens with a prefix-aware strategy so that a
        family name like "chrome" will match both "Chrome" and "Chrome Mobile" entries
        (normalized as "chrome" and "chromemobile").
        """

        if candidate_token is None:
            return False
        norm_candidate = normalize_token(candidate_token)
        for desired in desired_tokens:
            if norm_candidate == desired or norm_candidate.startswith(desired):
                return True
        return False

    def _filter_useragents(
        self, browsers_to_filter: Optional[Union[str, list[str]]] = None
    ) -> list[BrowserUserAgentData]:
        """Filter the user agents based on filters set in the instance, and an optional browser name.

        Args:
            browsers_to_filter (Union[str, list[str], None], optional): A specific browser name you
                want results for in this particular call. If None, don't apply the per-call browser
                filter. Case-insensitive and alias-aware.

        Returns:
            list[BrowserUserAgentData]: A filtered list of user agents.
        """

        # Normalize per-call browser filter if provided
        normalized_browsers_to_filter: Optional[set[str]] = None
        if browsers_to_filter:
            if isinstance(browsers_to_filter, str):
                normalized_browsers_to_filter = {normalize_token(browsers_to_filter)}
            else:
                normalized_browsers_to_filter = normalize_iterable(browsers_to_filter)
                normalized_browsers_to_filter = self._apply_aliases(
                    normalized_browsers_to_filter, _BROWSER_ALIASES
                )

        # Filter based on browser, os, platform type, browser version and percentage (weight).
        filtered_useragents = list(
            filter(
                lambda x: self._matches_token(x.get("browser"), self._normalized_browser_filters)
                and self._matches_token(x.get("os"), self._normalized_os_filters)
                and self._matches_token(x.get("type"), self._normalized_platform_filters)
                and x.get("browser_version_major_minor", 0) >= self.min_version
                and x.get("percent", 0) >= self.min_percentage,
                self.data_browsers,
            )
        )

        # Filter based on a specific browser name(s), if set.
        if normalized_browsers_to_filter:
            filtered_useragents = list(
                filter(
                    lambda x: self._matches_token(
                        x.get("browser"), normalized_browsers_to_filter
                    ),
                    filtered_useragents,
                )
            )

        return filtered_useragents

    def _make_fallback_entry(self) -> BrowserUserAgentData:
        """Return a fallback object that conforms to BrowserUserAgentData."""

        return {
            "useragent": self.fallback,
            "percent": 100.0,
            "type": "desktop",
            "device_brand": None,
            "browser": "Edge",
            "browser_version": "122.0.0.0",
            "browser_version_major_minor": 122.0,
            "os": "Windows",
            "os_version": "10",
            "platform": "Win32",
        }

    def getBrowser(self, browsers: Union[str, list[str]]) -> BrowserUserAgentData:
        """Get a browser user agent based on the filters.

        Args:
            browsers (str | list[str]): The browser name(s) to get. Special keyword "random" will
                return a random user-agent string across the instance's allowed browsers.

        Returns:
            BrowserUserAgentData: The user agent with additional data.
        """

        try:
            if browsers == "random":
                filtered_browsers = self._filter_useragents()
            else:
                filtered_browsers = self._filter_useragents(
                    browsers_to_filter=browsers
                )

            if not filtered_browsers:
                # No matches is not an "error" for valid inputs; use fallback silently (debug log)
                logger.debug(
                    "No user agents matched filters: browsers=%s, os=%s, platforms=%s, "
                    "min_version=%s, min_percentage=%s",
                    browsers,
                    self.browsers,
                    self.platforms,
                    self.min_version,
                    self.min_percentage,
                )
                return self._make_fallback_entry()

            # Pick a random browser user-agent from the filtered browsers
            return random.choice(filtered_browsers)  # noqa: S311
        except Exception as exc:  # pragma: no cover - unexpected errors
            logger.warning(
                f"Error occurred during getting browser(s): {browsers}, but was suppressed with fallback.",
                exc_info=exc,
            )
            return self._make_fallback_entry()

    def __getitem__(self, attr: str) -> Union[str, Any]:
        """Get a user agent by key lookup, as if it were a dictionary (i.e., `ua['random']`)."""

        return self.__getattr__(attr)

    def __getattr__(self, attr: Union[str, list[str]]) -> Union[str, Any]:
        """Get a user agent string by attribute lookup.

        Args:
            attr (str | list[str]): Browser name(s) to get. Special keyword "random" will return a
                user agent from any browser allowed by the instance's `self.browsers` filter.

        Returns:
            Union[str, Any]: The user agent string if not a `self.safe_attr`, otherwise raises
                AttributeError for unknown safe attributes to mimic Python's default behavior.
        """

        # Handle safe attributes and magic names to avoid unintended lookups
        if isinstance(attr, str):
            if _is_magic_name(attr) or attr in self.safe_attrs:
                # Defer to normal attribute lookup; if missing, raise AttributeError as usual
                return super().__getattribute__(attr)
        elif isinstance(attr, list):
            for item in attr:
                if item in self.safe_attrs:
                    return super().__getattribute__(item)

        # Fallback to browser resolution
        return self.getBrowser(attr)["useragent"]

    # ----------------- Convenience properties -----------------

    @property
    def chrome(self) -> str:
        """Get a random Chrome user agent."""

        return self.__getattr__(["Chrome", "Chrome Mobile", "Chrome Mobile iOS"])

    @property
    def googlechrome(self) -> str:
        """Get a random Chrome user agent."""

        return self.chrome

    @property
    def ff(self) -> str:
        """Get a random Firefox user agent."""

        return self.firefox

    @property
    def firefox(self) -> str:
        """Get a random Firefox user agent."""

        return self.__getattr__(["Firefox", "Firefox Mobile", "Firefox iOS"])

    @property
    def safari(self) -> str:
        """Get a random Safari user agent."""

        return self.__getattr__(["Safari", "Mobile Safari"])

    @property
    def opera(self) -> str:
        """Get a random Opera user agent."""

        return self.__getattr__(["Opera", "Opera Mobile"])

    @property
    def google(self) -> str:
        """Get a random Google user agent."""

        return self.__getattr__(["Google"])

    @property
    def edge(self) -> str:
        """Get a random Edge user agent."""

        return self.__getattr__(["Edge", "Edge Mobile"])

    @property
    def random(self) -> str:
        """Get a random user agent."""

        return self.__getattr__("random")

    # ----------------- Convenience data properties -----------------

    @property
    def getChrome(self) -> BrowserUserAgentData:
        """Get a random Chrome user agent, with additional data."""

        return self.getBrowser(["Chrome", "Chrome Mobile", "Chrome Mobile iOS"])

    @property
    def getFirefox(self) -> BrowserUserAgentData:
        """Get a random Firefox user agent, with additional data."""

        return self.getBrowser(["Firefox", "Firefox Mobile", "Firefox iOS"])

    @property
    def getSafari(self) -> BrowserUserAgentData:
        """Get a random Safari user agent, with additional data."""

        return self.getBrowser(["Safari", "Mobile Safari"])

    @property
    def getOpera(self) -> BrowserUserAgentData:
        """Get a random Opera user agent, with additional data."""

        return self.getBrowser(["Opera", "Opera Mobile"])

    @property
    def getGoogle(self) -> BrowserUserAgentData:
        """Get a random Google user agent, with additional data."""

        return self.getBrowser(["Google"])

    @property
    def getEdge(self) -> BrowserUserAgentData:
        """Get a random Edge user agent, with additional data."""

        return self.getBrowser(["Edge", "Edge Mobile"])

    @property
    def getRandom(self) -> BrowserUserAgentData:
        """Get a random user agent, with additional data."""

        return self.getBrowser("random")


# common alias
UserAgent = FakeUserAgent
