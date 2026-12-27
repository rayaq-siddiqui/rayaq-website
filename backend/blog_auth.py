import hashlib
import hmac
import secrets
import time

from werkzeug.security import check_password_hash, generate_password_hash

import blog

MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 1024
SESSION_SECONDS = 14 * 24 * 3600
MAX_FAILURES = 5
FAILURE_WINDOW_SECONDS = 15 * 60
MAX_TRACKED_CLIENTS = 1000

_failures = {}


def _digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _password_hash():
    with blog.connect() as connection:
        if connection is None:
            return None
        row = connection.execute("SELECT value FROM settings WHERE key = 'password_hash'").fetchone()
        return row["value"] if row else None


def is_configured():
    return _password_hash() is not None


def set_password(password):
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        raise ValueError(f"Use at least {MIN_PASSWORD_LENGTH} characters.")
    with blog.connect(create=True) as connection:
        connection.execute(
            "INSERT INTO settings (key, value) VALUES ('password_hash', ?)"
            " ON CONFLICT (key) DO UPDATE SET value = excluded.value",
            (generate_password_hash(password),),
        )
        connection.execute("DELETE FROM sessions")


def _recent_failures(client):
    cutoff = time.time() - FAILURE_WINDOW_SECONDS
    return [moment for moment in _failures.get(client, []) if moment > cutoff]


def is_locked_out(client):
    return len(_recent_failures(client)) >= MAX_FAILURES


def _record_failure(client):
    if client not in _failures and len(_failures) >= MAX_TRACKED_CLIENTS:
        _failures.pop(next(iter(_failures)))
    _failures[client] = [*_recent_failures(client), time.time()]


def log_in(password, client):
    """Return a new session token, or None when the password is wrong or the client is locked out."""
    stored = _password_hash()
    if stored is None or is_locked_out(client):
        return None
    if len(password) > MAX_PASSWORD_LENGTH or not check_password_hash(stored, password):
        _record_failure(client)
        return None
    _failures.pop(client, None)
    token = secrets.token_urlsafe(32)
    with blog.connect(create=True) as connection:
        connection.execute("DELETE FROM sessions WHERE expires_at < ?", (time.time(),))
        connection.execute(
            "INSERT INTO sessions VALUES (?, ?, ?)",
            (_digest(token), secrets.token_urlsafe(32), time.time() + SESSION_SECONDS),
        )
    return token


def csrf_token(token):
    """Return the session's CSRF token, or None when the session is missing or expired."""
    if not token:
        return None
    with blog.connect() as connection:
        if connection is None:
            return None
        row = connection.execute(
            "SELECT csrf_token FROM sessions WHERE token_hash = ? AND expires_at > ?", (_digest(token), time.time())
        ).fetchone()
        return row["csrf_token"] if row else None


def csrf_matches(expected, submitted):
    return hmac.compare_digest(expected.encode(), submitted.encode())


def log_out(token):
    with blog.connect() as connection:
        if connection is not None:
            connection.execute("DELETE FROM sessions WHERE token_hash = ?", (_digest(token),))
