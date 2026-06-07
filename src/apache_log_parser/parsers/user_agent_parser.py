from user_agents import parse as parse_user_agent

from apache_log_parser.models.client_info import ClientInfo

UNKNOWN = "Unknown"

# The `user_agents` library already collapses version info into a "family" name
# (e.g. "Chrome 32.0.1700.77" -> "Chrome", "Windows 10" -> "Windows"), which is
# the normalization the design calls for. We only need to align its naming with
# ours: its catch-all "Other" becomes our "Unknown", and "Mac OS X" becomes "Mac OS".
_OS_ALIASES = {
    "Other": UNKNOWN,
    "Mac OS X": "Mac OS",
}
_BROWSER_ALIASES = {
    "Other": UNKNOWN,
}


def parse_client_info(user_agent: str) -> ClientInfo:
    """Extract a normalized (OS, Browser) pair from a raw User-Agent string."""
    ua = parse_user_agent(user_agent)
    operating_system = _OS_ALIASES.get(ua.os.family, ua.os.family) or UNKNOWN
    browser = _BROWSER_ALIASES.get(ua.browser.family, ua.browser.family) or UNKNOWN
    return ClientInfo(operating_system=operating_system, browser=browser)
