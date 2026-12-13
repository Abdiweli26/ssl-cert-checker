"""Check when a website's SSL certificate expires.

Usage:
    python ssl_check.py google.com
    python ssl_check.py            (prompts for a URL if run in a terminal)
"""

import argparse
import socket
import ssl
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse

WARNING_DAYS = 30  # certificates expiring within this many days get "Warning"
TIMEOUT_SECONDS = 5  # how long to wait for the server before giving up
PORT = 443  # the standard HTTPS port

# OpenSSL's error code for "certificate has expired"
CERT_HAS_EXPIRED = 10


# ---------------------------------------------------------------------------
# Pure functions: no network, no printing. These are the ones to unit test.
# ---------------------------------------------------------------------------


def clean_hostname(raw_url):
    """Turn input like ' https://Google.com:443/search ' into 'google.com'.

    Returns None if no hostname can be found.
    """
    if not raw_url:
        return None

    text = raw_url.strip()
    if not text:
        return None

    # urlparse only finds the hostname when a scheme like https:// is present
    if "://" not in text:
        text = "https://" + text

    # .hostname drops the port and path, and lowercases the name
    return urlparse(text).hostname or None


def days_until(expiry, now=None):
    """Whole days from now until the expiry date (negative once it has passed)."""
    if now is None:
        now = datetime.now(timezone.utc)
    return (expiry - now).days


def get_status(days_left, warning_days=WARNING_DAYS):
    """Classify days left as 'OK', 'Warning' or 'Expired'."""
    if days_left < 0:
        return "Expired"
    if days_left <= warning_days:
        return "Warning"
    return "OK"


# ---------------------------------------------------------------------------
# Network functions: these talk to the real website.
# ---------------------------------------------------------------------------


def get_expiry_date(hostname):
    """Connect to the website and return its certificate's expiry date (UTC)."""
    context = ssl.create_default_context()

    # Open a network connection, then wrap it in TLS (this is where the
    # certificate gets checked). Both close automatically afterwards.
    with (
        socket.create_connection((hostname, PORT), timeout=TIMEOUT_SECONDS) as sock,
        context.wrap_socket(sock, server_hostname=hostname) as tls,
    ):
        cert = tls.getpeercert()

    # cert["notAfter"] looks like 'Mar  3 12:00:00 2027 GMT'
    timestamp = ssl.cert_time_to_seconds(cert["notAfter"])
    return datetime.fromtimestamp(timestamp, tz=timezone.utc)


def check_certificate(hostname):
    """Check a hostname and return (status, details) for the user."""
    try:
        expiry = get_expiry_date(hostname)

    # Most specific errors first: each one below is a type of OSError
    except ssl.SSLCertVerificationError as error:
        if error.verify_code == CERT_HAS_EXPIRED:
            return "Expired", "the certificate has expired"
        return "Invalid", error.verify_message
    except ssl.SSLError as error:
        return "Invalid", f"SSL error: {error.reason}"
    except socket.gaierror:
        return "Not found", "the domain could not be found"
    except TimeoutError:
        return "Timeout", f"no response within {TIMEOUT_SECONDS} seconds"
    except OSError as error:
        return "Connection error", error.strerror or str(error)

    days_left = days_until(expiry)
    status = get_status(days_left)
    return status, f"{days_left} days left (expires {expiry:%Y-%m-%d})"


# ---------------------------------------------------------------------------
# Main: reads the input, joins the pieces together, prints the result.
# ---------------------------------------------------------------------------


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check when a website's SSL certificate expires."
    )
    parser.add_argument(
        "url",
        nargs="?",
        help="the website to check, e.g. google.com",
    )
    args = parser.parse_args(argv)

    url = args.url

    # No URL given: ask for one, but only if a person is at the terminal
    if not url and sys.stdin.isatty():
        try:
            url = input("Enter a URL: ")
        except EOFError:
            url = None

    hostname = clean_hostname(url)
    if hostname is None:
        sys.exit("No valid URL provided. Usage: python ssl_check.py <url>")

    status, details = check_certificate(hostname)
    print(f"{hostname}: {status} - {details}")

    # Exit code 0 when the certificate is usable, 1 when it needs attention
    return 0 if status in ("OK", "Warning") else 1


if __name__ == "__main__":
    sys.exit(main())