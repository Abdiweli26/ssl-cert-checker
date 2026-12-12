"""Unit tests for ssl_check.py.

Only the pure functions are tested, so these never touch the internet.
Run with: pytest -v
"""

from datetime import datetime, timedelta, timezone

import pytest

from ssl_check import clean_hostname, days_until, get_status, main

# A fixed "now" so the date tests give the same result every time they run
NOW = datetime(2024, 1, 1, tzinfo=timezone.utc)


# --- clean_hostname --------------------------------------------------------


def test_clean_hostname_full_url_with_port_and_path():
    assert clean_hostname("https://Google.com:443/search") == "google.com"


def test_clean_hostname_strips_spaces():
    assert clean_hostname("  https://example.org  ") == "example.org"


def test_clean_hostname_plain_domain():
    assert clean_hostname("example.org") == "example.org"


def test_clean_hostname_keeps_subdomain():
    result = clean_hostname("http://subdomain.example.com/path")
    assert result == "subdomain.example.com"


def test_clean_hostname_empty_string():
    assert clean_hostname("") is None


def test_clean_hostname_none():
    assert clean_hostname(None) is None


def test_clean_hostname_only_spaces():
    assert clean_hostname("   ") is None


# --- get_status ------------------------------------------------------------


def test_get_status_ok():
    assert get_status(90) == "OK"


def test_get_status_just_above_warning():
    assert get_status(31) == "OK"


def test_get_status_on_warning_boundary():
    assert get_status(30) == "Warning"


def test_get_status_expires_today():
    assert get_status(0) == "Warning"


def test_get_status_expired():
    assert get_status(-1) == "Expired"


# --- days_until ------------------------------------------------------------


def test_days_until_future_date():
    expiry = NOW + timedelta(days=10)
    assert days_until(expiry, NOW) == 10


def test_days_until_past_date():
    expiry = NOW - timedelta(days=5)
    assert days_until(expiry, NOW) == -5


def test_days_until_partial_day_rounds_down():
    expiry = NOW + timedelta(hours=23)
    assert days_until(expiry, NOW) == 0


# --- main (no network needed) ----------------------------------------------


def test_main_exits_when_no_url_given():
    # Under pytest nobody is at the terminal, so main() exits without asking
    with pytest.raises(SystemExit) as exit_info:
        main([])
    assert exit_info.value.code != 0

    