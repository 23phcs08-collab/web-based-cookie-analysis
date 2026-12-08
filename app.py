import os
import secrets
import requests

from flask import Flask, render_template, request, redirect, url_for, make_response
from urllib.parse import urlparse
from dotenv import load_dotenv

from cookie_parser import parse_cookie_string
from validators import validate_cookie_record
from risk_classifier import classify_risk
from pattern_detector import run_all_pattern_checks
from report import build_summary
from insights import generate_insights

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from .env")

USERS = {
    os.getenv("ADMIN_USERNAME"): os.getenv("ADMIN_PASSWORD"),
    os.getenv("STUDENT_USERNAME"): os.getenv("STUDENT_PASSWORD"),
}

if not all(USERS.values()) or None in USERS:
    raise RuntimeError("Login credentials are missing from .env")

SESSION_COOKIE_NAME = "session_id"

import os
from dotenv import load_dotenv

load_dotenv()

USERS = {
    os.getenv("ADMIN_USERNAME"): os.getenv("ADMIN_PASSWORD"),
    os.getenv("STUDENT_USERNAME"): os.getenv("STUDENT_PASSWORD"),
}
if not all(USERS.values()) or None in USERS:
    raise RuntimeError("Login credentials are missing from .env")
SESSION_COOKIE_NAME = "session_id"


@app.route("/", methods=["GET"])
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username in USERS and USERS[username] == password:
            token = secrets.token_hex(16)

            resp = make_response(redirect(url_for("dashboard")))
            resp.set_cookie(
                SESSION_COOKIE_NAME,
                token,
                httponly=True,
                secure=False,  # Set True when using HTTPS
                samesite="Lax",
                path="/",
            )
            return resp
        else:
            error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/dashboard", methods=["GET"])
def dashboard():
    session_cookie_value = request.cookies.get(SESSION_COOKIE_NAME)

    if not session_cookie_value:
        return redirect(url_for("login"))

    raw_line = (
        f"{SESSION_COOKIE_NAME}={session_cookie_value}; "
        "Path=/; HttpOnly; SameSite=Lax"
    )

    record = parse_cookie_string(raw_line)
    is_valid, reason = validate_cookie_record(record)

    return render_template(
        "dashboard.html",
        record=record,
        is_valid=is_valid,
        reason=reason,
        raw_line=raw_line,
    )


@app.route("/scan", methods=["GET", "POST"])
def scan():
    if not request.cookies.get(SESSION_COOKIE_NAME):
        return redirect(url_for("login"))

    results = None
    patterns = None
    summary = None
    security_insights = None
    target_url = ""
    fetch_error = None

    if request.method == "POST":
        target_url = request.form.get("url", "").strip()
        parsed_target = urlparse(target_url)

        if (
            parsed_target.scheme not in ("http", "https")
            or not parsed_target.netloc
        ):
            fetch_error = (
                "Enter a full URL starting with http:// or https://"
            )
        else:
            try:
                resp = requests.get(
                    target_url,
                    timeout=8,
                    allow_redirects=True,
                    headers={
                        "User-Agent": "cookie-security-lab/1.0"
                    },
                )

                raw_cookie_lines = []

                for hop in list(resp.history) + [resp]:
                    raw_cookie_lines.extend(
                        hop.raw.headers.getlist("Set-Cookie")
                    )

                results = []

                for raw_line in raw_cookie_lines:
                    record = parse_cookie_string(raw_line)
                    is_valid, reason = validate_cookie_record(record)
                    risk = classify_risk(record)

                    results.append({
                        "record": record,
                        "is_valid": is_valid,
                        "reason": reason,
                        "raw_line": raw_line,
                        "risk": risk,
                    })

                if not raw_cookie_lines:
                    fetch_error = (
                        "That page responded, but didn't set any cookies."
                    )
                else:
                    # Phase 2: Pattern detection
                    patterns = run_all_pattern_checks(results)

                    # Phase 3: Data analysis and summary
                    summary = build_summary(results)

                    # Phase 4: Security insights and recommendations
                    security_insights = generate_insights(results)

            except requests.exceptions.SSLError:
                fetch_error = (
                    "SSL/certificate error while connecting to that URL."
                )
            except requests.exceptions.ConnectionError:
                fetch_error = (
                    "Could not connect to that URL. "
                    "Check the address and try again."
                )
            except requests.exceptions.Timeout:
                fetch_error = "The request timed out."
            except requests.exceptions.RequestException as e:
                fetch_error = f"Request failed: {e}"

    return render_template(
        "scan.html",
        results=results,
        patterns=patterns,
        summary=summary,
        security_insights=security_insights,
        target_url=target_url,
        fetch_error=fetch_error,
    )


@app.route("/logout", methods=["POST"])
def logout():
    resp = make_response(redirect(url_for("login")))
    resp.delete_cookie(SESSION_COOKIE_NAME, path="/")
    return resp


if __name__ == "__main__":
    app.run(debug=False)