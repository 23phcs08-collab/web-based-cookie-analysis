
from flask import Flask, render_template, request, jsonify

# --- Phase 1 Imports ---
from cookie_parser import parse_cookie_string
from validators import validate_cookie_record

# --- Phase 2 Imports ---
from risk_classifier import classify_all, summarize_risk_counts
from pattern_detector import run_all_pattern_checks

# --- Phase 3 Imports ---
from analysis import flag_frequency, group_by_domain
from report import build_summary, table_rows

app = Flask(__name__)
app.secret_key = "cookie-security-lab-secret-key" # Required if you use sessions for login

# =====================================================================
# YOUR EXISTING ROUTES GO HERE
# (Keep your existing @app.route for /login, /dashboard, /scan, /logout)
# =====================================================================

@app.route("/")
def index():
    # Redirect to your login page, or render your dashboard if already logged in
    # For now, we'll just point to your existing login page
    return render_template("login.html") 

# Example of where your existing scan route might be:
# @app.route("/scan", methods=["GET", "POST"])
# def scan():
#     # ... your existing single cookie scan logic ...
#     return render_template("results.html", ...)

# =====================================================================
# PHASE 1, 2 & 3: BULK ANALYSIS ROUTES (NEW)
# =====================================================================

def _process_lines(raw_lines):
    """Helper: Phase 1 - Parse and validate every line."""
    records, skipped = [], []
    for line in raw_lines:
        line = line.strip()
        if not line:
            continue
        parsed = parse_cookie_string(line)
        ok, reason = validate_cookie_record(parsed)
        if ok:
            records.append(parsed)
        else:
            skipped.append({"line": line, "reason": reason})
    return records, skipped

def _build_view(records, skipped):
    """Helper: Run Phase 2 + Phase 3 on validated Phase 1 records."""
    classified   = classify_all(records)
    patterns     = run_all_pattern_checks(classified)
    risk_counts  = summarize_risk_counts(classified)
    summary      = build_summary(classified)
    rows         = table_rows(classified)
    frequency    = flag_frequency(classified)
    domains      = group_by_domain(classified)
    
    return {
        "records":      records,
        "classified":   classified,
        "patterns":     patterns,
        "risk_counts":  risk_counts,
        "summary":      summary,
        "rows":         rows,
        "frequency":    frequency,
        "domains":      domains,
        "skipped":      skipped,
    }

@app.route("/bulk-analyze", methods=["GET", "POST"])
def bulk_analyze():
    """Handles the Phase 2 & 3 bulk cookie analysis form."""
    if request.method == "POST":
        raw_text = request.form.get("cookies", "")
        lines = raw_text.splitlines()
        
        records, skipped = _process_lines(lines)
        
        if not records:
            return render_template("bulk_analyze.html", error="No valid cookies found. Check your input.", skipped=skipped)
        
        view = _build_view(records, skipped)
        
        # Pass the data to the new bulk_results.html template
        return render_template("bulk_results.html", result=view)
    
    # If GET request, show the input form
    return render_template("bulk_analyze.html")

@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """JSON API endpoint for programmatic testing of Phase 2 & 3."""
    data = request.get_json(silent=True) or {}
    text = data.get("cookies", "")
    lines = text.splitlines()
    
    records, skipped = _process_lines(lines)
    view = _build_view(records, skipped)

    return jsonify({
        "phase1_records": view["records"],
        "phase2_classification": [
            {"name": item["record"].get("name"), "risk": item["risk"]}
            for item in view["classified"]
        ],
        "phase2_patterns":  view["patterns"],
        "phase3_summary":   view["summary"],
        "phase3_rows":      view["rows"],
        "skipped":          view["skipped"],
    })

# =====================================================================
# MAIN GUARD - MUST BE THE VERY LAST THING IN THE FILE
# =====================================================================
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)