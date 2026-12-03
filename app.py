import hmac
import json
import os
import secrets
import time
from functools import wraps

from flask import (Flask, abort, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

VULN = os.environ.get("VULN_MODE") == "1"
HASH_METHOD = "pbkdf2:sha256"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = "dev" if VULN else secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=not VULN,
    SESSION_COOKIE_SAMESITE=None if VULN else "Strict",
    # False only for local HTTP practice; set True in any HTTPS deployment.
    SESSION_COOKIE_SECURE=False,
    PERMANENT_SESSION_LIFETIME=900,  # 15 minutes
)

try:
    with open(os.path.join(BASE_DIR, "users.json"), encoding="utf-8") as f:
        USERS = json.load(f)
except (FileNotFoundError, json.JSONDecodeError):
    raise SystemExit("users.json is missing or invalid. Run: python create_users.py")

# Equalises response timing for unknown usernames.
DUMMY_HASH = generate_password_hash("dummy", method=HASH_METHOD)

MAX_FAILS, WINDOW = 5, 60         # 5 failures per 60 s per (IP, username)
IP_MAX_FAILS, IP_WINDOW = 20, 60  # 20 failures per 60 s per IP (anti-spraying)
MAX_TRACKED = 1000                # cap before pruning expired entries
FAILS = {}                        # (ip, username) -> (count, first_failure_time)
IP_FAILS = {}                     # ip -> (count, first_failure_time)


def prune_expired(store, window, now):
    if len(store) <= MAX_TRACKED:
        return
    expired = [k for k, (_, first) in store.items() if now - first > window]
    for k in expired:
        store.pop(k, None)


def is_locked(store, key, max_fails, window):
    now = time.time()
    count, first = store.get(key, (0, 0))
    if now - first > window:
        store.pop(key, None)
        return False
    return count >= max_fails


def record_failure(store, key, window):
    now = time.time()
    prune_expired(store, window, now)
    count, first = store.get(key, (0, now))
    if now - first > window:
        store[key] = (1, now)
    else:
        store[key] = (count + 1, first)


def csrf_ok():
    if VULN:
        return True
    sent = request.form.get("csrf", "")
    return hmac.compare_digest(sent, session.get("csrf", ""))


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


@app.after_request
def security_headers(resp):
    if not VULN:
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'")
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Cache-Control"] = "no-store"
    return resp


def render_login():
    session.setdefault("csrf", secrets.token_urlsafe(32))
    error = session.pop("login_error", None)
    return render_template("login.html", csrf=session["csrf"], error=error)


def fail_login(message):
    session["login_error"] = message
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_login()

    if not csrf_ok():
        abort(400)

    username = request.form.get("username", "").strip()[:64]
    password = request.form.get("password", "")[:128]
    ip = request.remote_addr
    key = (ip, username.lower())

    if not VULN and (
        is_locked(FAILS, key, MAX_FAILS, WINDOW)
        or is_locked(IP_FAILS, ip, IP_MAX_FAILS, IP_WINDOW)
    ):
        return fail_login("Too many attempts. Try again later.")

    user = USERS.get(username)

    if VULN:
        # Weakness: distinct messages allow username enumeration.
        if user is None:
            return fail_login("Unknown user.")
        if not check_password_hash(user["hash"], password):
            return fail_login("Wrong password.")
    else:
        valid = check_password_hash(
            user["hash"] if user else DUMMY_HASH, password)
        if not (user and valid):
            record_failure(FAILS, key, WINDOW)
            record_failure(IP_FAILS, ip, IP_WINDOW)
            return fail_login("Invalid username or password.")

    FAILS.pop(key, None)
    session.clear()  # prevents session fixation
    session.permanent = True
    session["user"] = username
    session["role"] = user["role"]
    session["csrf"] = secrets.token_urlsafe(32)
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=session["user"],
                           role=session["role"], csrf=session["csrf"])


@app.route("/logout", methods=["POST"])
def logout():
    if not csrf_ok():
        abort(400)
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    print("WARNING: training lab only. Never deploy or expose this app.")
    print(f"Mode: {'VULNERABLE' if VULN else 'HARDENED'}")
    app.run(host="127.0.0.1", port=5000, debug=False)