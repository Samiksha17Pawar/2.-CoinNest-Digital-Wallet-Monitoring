"""Simple administrator authentication for the CoinNest CLI."""

import readline  # noqa: F401
import getpass
import hashlib
import hmac
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)


_PASSWORD_SALT = b"coinnest-local-cli-demo-v1"


def _password_digest(password):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), _PASSWORD_SALT, 200_000
    )


def authenticate(username, password):
    """Validate the configured administrator credentials."""
    expected_username = os.getenv("COINNEST_ADMIN_USERNAME", "admin")
    expected_password = os.getenv("COINNEST_ADMIN_PASSWORD", "1234")
    username_matches = hmac.compare_digest(
        username.encode("utf-8"), expected_username.encode("utf-8")
    )
    password_matches = hmac.compare_digest(
        _password_digest(password), _password_digest(expected_password)
    )
    return username_matches and password_matches


def login(max_attempts=3):
    """Show the login screen and allow a limited number of attempts."""
    print("\n" + "=" * 54)
    print("                 COINNEST")
    print("       DIGITAL WALLET MONITORING SYSTEM")
    print("=" * 54)
    print("                    ADMIN LOGIN")

    try:
        for attempt in range(1, max_attempts + 1):
            username = input("Username: ").strip()
            password = getpass.getpass("Password: ", echo_char="*")
            if authenticate(username, password):
                print("\nLogin successful. Welcome to CoinNest!")
                return True
            remaining = max_attempts - attempt
            print("Invalid username or password.")
            if remaining:
                print(f"Attempts remaining: {remaining}")

    except (KeyboardInterrupt, EOFError):
        print("\nLogin cancelled. Thank you for using CoinNest.")
        return False

    print("\nMaximum login attempts reached. Exiting CoinNest.")
    return False
