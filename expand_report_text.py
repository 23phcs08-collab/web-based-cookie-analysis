"""
expand_report_text.py
Provides comprehensive, high-density, original academic text content
for all 11 chapters of the project report to achieve the target 50-60 page volume.
"""

CHAPTER_2_EXPANSIONS = {
    "persistence_taxonomy_intro": (
        "In modern web application engineering, state persistence across HTTP transactions can be achieved through multiple client-side "
        "and server-side mechanisms. To rigorously understand why cookies remain the predominant vector for authenticated session management—and "
        "why their misconfiguration poses uniquely catastrophic risks—it is essential to establish a comparative taxonomy of web persistence "
        "technologies. Modern browser engines support six distinct storage mechanisms: HTTP Cookies, Web Storage (LocalStorage and SessionStorage), "
        "IndexedDB, Web SQL (now deprecated), Cache API, and In-Memory Execution States."
    ),
    "persistence_table_headers": ["Persistence Mechanism", "Storage Limit", "Access Scope / Security", "Network Behavior", "Primary Vulnerability"],
    "persistence_table_data": [
        ["HTTP Cookies (RFC 6265)", "4 KB per domain, ~50 cookies", "Origin + Path; Script-inaccessible if HttpOnly set", "Automatically sent in HTTP request headers", "XSS theft (if non-HttpOnly), CSRF (if non-SameSite), MitM"],
        ["LocalStorage (Web Storage API)", "5 MB - 10 MB per origin", "Same-Origin Policy; Permanently accessible via JS", "Never sent automatically; requires explicit JS attachment", "Directly accessible to any injected XSS payload; no HttpOnly equivalent"],
        ["SessionStorage (Web Storage API)", "5 MB per origin/tab", "Same-Origin + Tab specific; Cleared on tab close", "Never sent automatically; requires explicit JS attachment", "XSS vulnerability within active tab context"],
        ["IndexedDB (W3C Standard)", "50 MB - Multi-GB", "Same-Origin Policy; Asynchronous transactional NoSQL", "Never sent automatically; requires client script management", "Complex structured data exposure via XSS; prototype pollution"],
        ["In-Memory JavaScript State", "Bounded by heap memory", "Execution context only; Cleared on page refresh/navigate", "Never sent automatically; manual bearer token dispatch", "Lost on page reload; vulnerable to heap memory dumping via XSS"],
        ["HTTP Authorization Header", "N/A (Header field)", "Managed in client storage or memory; Attached to requests", "Sent explicitly by client fetch/XHR (Bearer/Basic)", "Token must be stored in LocalStorage or Memory, creating storage trade-offs"]
    ],
    "persistence_taxonomy_analysis": (
        "As demonstrated in the taxonomy, HTTP Cookies occupy a unique architectural niche: they are the only persistence mechanism natively supported "
        "by user agents that can be made entirely invisible to client-side scripts (via the HttpOnly directive) while automatically participating in network "
        "requests. This dual capability makes cookies the industry-standard choice for high-security session credentials. However, this same automatic "
        "inclusion behavior creates the ambient credential problem that underpins Cross-Site Request Forgery (CSRF). When developers store authentication "
        "tokens in LocalStorage to circumvent CSRF, they simultaneously expose their tokens to trivial exfiltration via any minor XSS flaw. Thus, properly "
        "configured cookies—employing HttpOnly, Secure, and SameSite—remain the most robust defensive state management mechanism available in web engineering."
    ),
    "browser_policies_text": (
        "The security landscape surrounding cookies has undergone profound structural shifts over the past five years, driven by browser vendors seeking "
        "to balance application functionality with privacy and security. Historically, user agents defaulted to a permissive posture: cookies were sent "
        "in all cross-site contexts, and missing attributes were treated leniently. Today, three major policy shifts dominate modern web environments:\n\n"
        "1. Chrome's SameSite=Lax-by-Default (Chrome 80+): Prior to 2020, cookies lacking an explicit SameSite attribute defaulted to SameSite=None, meaning "
        "they were attached to every third-party request. Google Chrome fundamentally shifted this paradigm by treating cookies without a specified SameSite "
        "attribute as SameSite=Lax by default. Furthermore, Chrome enforced that any cookie explicitly declaring SameSite=None must also assert the Secure flag. "
        "However, legacy enterprise backends, mobile webviews, and non-Chromium browsers do not uniformly enforce this behavior, creating a hazardous reliance "
        "on client-side defaults rather than explicit server-side directives.\n\n"
        "2. The Two-Minute Lax Exception (Lax+POST Bypass): To mitigate breaking changes during the SameSite rollout, Chrome implemented a temporary permissive "
        "window wherein cookies set within the last 120 seconds without an explicit SameSite attribute are transmitted on top-level cross-site POST requests. "
        "Security researchers quickly demonstrated that attackers could trigger state-changing actions by immediately launching a CSRF attack right after a "
        "victim logs in, demonstrating that implicit defaults are insufficient for robust defense-in-depth.\n\n"
        "3. Third-Party Cookie Deprecation and CHIPS (Cookies Having Independent Partitioned State): In response to privacy regulations (GDPR, CCPA), major browsers "
        "(Safari via ITP, Firefox via ETP, and Chrome via Privacy Sandbox) are actively deprecating unpartitioned third-party cookies. RFC 6265bis introduces the "
        "'Partitioned' attribute, which partitions cookies by top-level site, preventing cross-site tracking while preserving embedded widget functionality.\n\n"
        "4. Cookie Prefixes (__Host- and __Secure-): Standard RFC 6265 parsing allows subdomains to overwrite parent cookies (cookie tossing). To prevent this, "
        "RFC 6265bis introduced cryptographic cookie prefixes. A cookie named with the prefix '__Secure-' must have the Secure flag set and originate from HTTPS. "
        "A cookie named with '__Host-' must assert Secure, have Path=/, and must NOT contain a Domain attribute (binding it exclusively to the host that issued it)."
    ),
    "ebnf_grammar_text": (
        "To establish deterministic parsing, our engine implements a formal grammar reflecting RFC 6265 syntax. The Extended Backus-Naur Form (EBNF) definition "
        "governing Set-Cookie header generation and parsing is modeled as follows:\n\n"
        "  Set-Cookie-Header   = \"Set-Cookie:\" SP set-cookie-string\n"
        "  set-cookie-string   = cookie-pair *( \";\" SP cookie-av )\n"
        "  cookie-pair         = cookie-name \"=\" cookie-value\n"
        "  cookie-name         = 1*token\n"
        "  cookie-value        = *cookie-octet / ( DQUOTE *cookie-octet DQUOTE )\n"
        "  cookie-octet        = %x21 / %x23-2B / %x2D-3A / %x3C-5B / %x5D-7E\n"
        "                        ; Any US-ASCII character except CTLs, whitespace, DQUOTE, comma, semicolon, and backslash\n"
        "  token               = 1*<any CHAR except CTLs or separators>\n"
        "  cookie-av           = expires-av / max-age-av / domain-av /\n"
        "                        path-av / secure-av / httponly-av /\n"
        "                        samesite-av / extension-av\n"
        "  secure-av           = \"Secure\"\n"
        "  httponly-av         = \"HttpOnly\"\n"
        "  samesite-av         = \"SameSite=\" ( \"Strict\" / \"Lax\" / \"None\" )\n"
        "  domain-av           = \"Domain=\" domain-value\n"
        "  path-av             = \"Path=\" path-value\n"
        "  expires-av          = \"Expires=\" sane-cookie-date\n"
        "  max-age-av          = \"Max-Age=\" 1*DIGIT\n\n"
        "Understanding this formal grammar is crucial for software verification: deviations in delimiters, malformed attribute-value pairs, or unquoted "
        "special characters violate RFC 6265 constraints and are systematically flagged by our validation engine."
    )
}

CHAPTER_3_EXPANSIONS = {
    "ieee_srs_intro": (
        "In accordance with IEEE Standard 830-1998 (Recommended Practice for Software Requirements Specifications), the functional objectives "
        "of the Automated Cookie Security Analysis Engine are formally articulated into unambiguous, verifiable software requirements (FR-01 through FR-12). "
        "Each requirement specifies the operational trigger, precondition, functional transformation, and expected postcondition."
    ),
    "functional_requirements_table_headers": ["Req ID", "Requirement Designation", "Trigger / Input", "Algorithmic Operation", "Postcondition / Deliverable"],
    "functional_requirements_table_data": [
        ["FR-01", "Multi-Modal Ingestion Dispatch", "CLI selection (1, 2, 3) or Web route", "Routes input stream to manual buffer, file reader, CSV loader, or network client", "Uniform array of raw string or structured records"],
        ["FR-02", "RFC Tokenization & Disassembly", "Raw Set-Cookie header string", "Splits string on ';' and '='; maps attributes to standard dict keys", "Structured dictionary record with default flags"],
        ["FR-03", "Syntactic Sanity Filtering", "Structured cookie record dict", "Evaluates name characters against alphanumeric/safe regex; checks values", "Boolean validity flag and descriptive reason string"],
        ["FR-04", "Mathematical Risk Scoring", "Validated cookie record dict", "Applies penalty scoring function based on Secure, HttpOnly, SameSite", "Integer score (0-6) and categorized risk level (low/medium/high)"],
        ["FR-05", "Textual Justification Synthesis", "Scored cookie record", "Appends explicit vulnerability descriptions for every missing attribute", "List of human-readable security deficiency reasons"],
        ["FR-06", "Duplicate Name Anomaly Detection", "Classified collection of records", "Hash map frequency count on cookie names within single scan batch", "List of duplicate cookie names and occurrence counts"],
        ["FR-07", "High-Risk Domain Clustering", "Classified collection of records", "Filters for high-risk cookies; aggregates by domain; evaluates threshold >= 2", "List of high-risk cluster domains and high-risk cookie counts"],
        ["FR-08", "Weak Token Length Heuristic", "Classified collection of records", "Evaluates string length of cookie value; flags values with 0 < len < 6", "List of anomalous cookie records with weak entropy warnings"],
        ["FR-09", "Missing-Flag Frequency Analytics", "Classified collection of records", "Iterates across dataset; computes missing counts and percentages", "Summary dictionary with raw counts and normalized percentages"],
        ["FR-10", "Domain-Level Hierarchical Grouping", "Classified collection of records", "Structures flat records into domain-keyed dictionary with risk metrics", "Multi-level dictionary mapping host to cookies and risk tallies"],
        ["FR-11", "Contextual Advisory Generation", "Summary metrics and pattern findings", "Evaluates dataset trends; maps predominant flaws to remediation steps", "Advisory object containing narrative insights and recommendations"],
        ["FR-12", "Multi-Hop Redirect Live Harvesting", "Target URL via Web UI", "Executes HTTP request; iterates over response.history; extracts all headers", "Aggregated list of cookies across all intermediate redirect hops"]
    ],
    "non_functional_requirements_headers": ["NFR ID", "Quality Attribute", "Specification Metric", "Verification Methodology"],
    "non_functional_requirements_data": [
        ["NFR-01", "Execution Performance", "Parsing and classification throughput >= 5,000 records/sec on standard CPU", "Automated time profiling over 10,000 synthetic cookie benchmark"],
        ["NFR-02", "Record Parity Integrity", "100% parity: Records Ingested == Records Classified == Records Summarized", "Automated pipeline integrity check assertion in main.py"],
        ["NFR-03", "Deterministic Repeatability", "Identical input must produce identical score, risk level, and reasons 100% of the time", "Idempotence regression tests across test suite"],
        ["NFR-04", "Zero Analytical Footprint", "Core parsing, scoring, and pattern logic must require zero third-party packages", "Verification of import statements in core analytical modules"],
        ["NFR-05", "Network Fault Tolerance", "Remote scanner must gracefully handle SSL errors, timeouts, and connection drops", "Exception handling test matrix wrapping requests.exceptions"],
        ["NFR-06", "Platform Portability", "Identical execution behavior across Windows 10/11, POSIX Linux, and macOS", "Cross-platform execution verification using standard Python runtime"],
        ["NFR-07", "Information Security", "Web dashboard must enforce authenticated sessions with secure cookie defaults", "Session validation on all protected Flask endpoints (/dashboard, /scan)"],
        ["NFR-08", "Code Maintainability", "Modular separation of concerns; maximum cyclomatic complexity <= 10 per function", "Static analysis and clean functional decomposition"]
    ]
}

CHAPTER_6_EXPANSIONS = {
    "dfd_descriptions": (
        "To formalize the functional transformations occurring within the system, this section models the platform using Structured Systems "
        "Analysis and Design Methodology (SSADM) via Data Flow Diagrams (DFD) at Level 0 (Context Diagram), Level 1 (Macro Process Decomposition), "
        "and Level 2 (Micro Functional Processing)."
    ),
    "dfd_level_0_ascii": (
        "+---------------------------------------------------------------------------------------------------+\n"
        "|                                     DATA FLOW DIAGRAM - LEVEL 0                                   |\n"
        "|                                          (CONTEXT DIAGRAM)                                        |\n"
        "+---------------------------------------------------------------------------------------------------+\n\n"
        "           +------------------------+                    +-------------------------+\n"
        "           |      Human User        |                    |   Remote Web Server     |\n"
        "           | (Auditor / Developer)  |                    | (Target HTTP Endpoint)  |\n"
        "           +------------------------+                    +-------------------------+\n"
        "                 |             ^                               |             ^\n"
        "    Input Stream |             | Visual Reports/      HTTP GET |             | Set-Cookie\n"
        "    (CLI / Web)  |             | Telemetry Dashboard   Request |             | Headers\n"
        "                 v             |                               v             |\n"
        "           +-----------------------------------------------------------------------+\n"
        "           |                                                                       |\n"
        "           |                             PROCESS 0.0                               |\n"
        "           |        AUTOMATED COOKIE SECURITY ANALYSIS & AUDITING ENGINE           |\n"
        "           |                                                                       |\n"
        "           +-----------------------------------------------------------------------+\n"
        "                                           |                     ^\n"
        "                              Store Raw    |                     | Read Datasets /\n"
        "                              Telemetry    v                     | Configuration\n"
        "                                   +---------------------------------+\n"
        "                                   |          DATA STORE D1          |\n"
        "                                   |   CSV Datasets / Sample Files   |\n"
        "                                   +---------------------------------+\n"
    ),
    "dfd_level_1_ascii": (
        "+---------------------------------------------------------------------------------------------------+\n"
        "|                                     DATA FLOW DIAGRAM - LEVEL 1                                   |\n"
        "|                                      (PROCESS DECOMPOSITION)                                      |\n"
        "+---------------------------------------------------------------------------------------------------+\n\n"
        "  [User Input / Files / Network] \n"
        "                |\n"
        "                v\n"
        "       +-----------------+\n"
        "       |   PROCESS 1.0   | --> Tokenizes raw string; isolates name, value, attributes\n"
        "       | Lexical Parsing |\n"
        "       +-----------------+\n"
        "                |\n"
        "                | (Raw Parsed Dict)\n"
        "                v\n"
        "       +-----------------+\n"
        "       |   PROCESS 2.0   | --> Validates naming characters, value presence, SameSite enumeration\n"
        "       | Sanity Filter   |\n"
        "       +-----------------+\n"
        "                |\n"
        "                | (Validated Records)\n"
        "                v\n"
        "       +-----------------+\n"
        "       |   PROCESS 3.0   | --> Evaluates missing flags; computes penalty score; assigns risk tier\n"
        "       |  Risk Scoring   |\n"
        "       +-----------------+\n"
        "                |\n"
        "                | (Classified Records)\n"
        "                +---------------------------------------+\n"
        "                |                                       |\n"
        "                v                                       v\n"
        "       +-----------------+                     +-----------------+\n"
        "       |   PROCESS 4.0   |                     |   PROCESS 5.0   |\n"
        "       | Pattern Detect  |                     |  Data Grouping  |\n"
        "       +-----------------+                     +-----------------+\n"
        "         (Duplicates, Clusters, Weak Tokens)     (Domain Trees, Missing Flag %)\n"
        "                |                                       |\n"
        "                +-------------------+-------------------+\n"
        "                                    |\n"
        "                                    v\n"
        "                           +-----------------+\n"
        "                           |   PROCESS 6.0   |\n"
        "                           | Telemetry & UX  |\n"
        "                           +-----------------+\n"
        "                             (Insights, Tables, Flask Web Dashboard)\n"
    )
}

CHAPTER_7_EXPANSIONS = {
    "edge_cases_headers": ["Edge Case Scenario", "Raw Header Input Sample", "Parsing Behavior", "Validation Result", "Security Rationale"],
    "edge_cases_data": [
        ["Duplicate Semicolons", "id=123;; Domain=test.com;; Secure", "Whitespace stripped; empty segments ignored", "Valid Record", "Prevents buffer parsing errors caused by sloppy delimiter spacing"],
        ["Missing Value Component", "session_id=; Domain=test.com; Secure", "Parsed as name='session_id', value=''", "Invalid: 'no value'", "Empty values cannot establish valid authentication state; rejected"],
        ["No Delimiter in First Part", "brokenvalue; Domain=test.com", "Parsed as name='brokenvalue', value=None", "Invalid: 'no value'", "Violates mandatory RFC cookie-pair grammar"],
        ["Case Variation in Flags", "id=123; SECURE; httpONLY", "Flags converted to lower(); secure=True, httponly=True", "Valid Record", "RFC 6265 mandates case-insensitive attribute processing"],
        ["Unknown Extension Directives", "id=123; Priority=High; Partitioned", "Unknown key-value pairs and flags silently bypassed", "Valid Record", "Preserves forward compatibility with future browser RFC extensions"],
        ["Whitespace Surrounding Values", "id = abc 123 ; Domain= example.com ", "Keys and values trimmed via strip()", "Valid Record", "Removes protocol transmission whitespace artifacts"],
        ["Illegal Special Characters in Name", "user$token#=xyz; Secure", "Regex alphanumeric/underscore/hyphen check fails", "Invalid: 'invalid characters'", "Prevents header injection and delimiter confusion attacks"],
        ["Invalid SameSite Enumeration", "id=123; SameSite=InvalidValue", "SameSite parsed as 'InvalidValue'", "Invalid: 'invalid SameSite'", "Strict validation prevents invalid security assumptions"],
        ["Quoted Cookie Value", 'token="quoted_secret_value"; Secure', 'Quotes retained as part of literal string value', "Valid Record", "Complies with RFC 6265 DQUOTE value specification"],
        ["Numeric SameSite Value", "id=123; SameSite=0", "Parsed as string '0'; fails enumeration check", "Invalid: 'invalid SameSite'", "Rejects non-string enumerated attributes"]
    ],
    "test_matrix_headers": ["Test ID", "Raw Cookie Directive Input", "Expected Score", "Expected Tier", "Identified Reasons", "Verification"],
    "test_matrix_data": [
        ["TC-01", "session=abc; Domain=site.com; Secure; HttpOnly; SameSite=Strict", "0", "LOW", "All key protections set", "PASS"],
        ["TC-02", "session=abc; Domain=site.com; Secure; HttpOnly; SameSite=Lax", "1", "LOW", "SameSite=Lax (Strict preferred)", "PASS"],
        ["TC-03", "session=abc; Domain=site.com; HttpOnly; SameSite=Strict", "2", "MEDIUM", "Secure flag missing", "PASS"],
        ["TC-04", "session=abc; Domain=site.com; Secure; SameSite=Strict", "2", "MEDIUM", "HttpOnly flag missing", "PASS"],
        ["TC-05", "session=abc; Domain=site.com; Secure; HttpOnly", "2", "MEDIUM", "SameSite missing/None", "PASS"],
        ["TC-06", "session=abc; Domain=site.com; Secure; HttpOnly; SameSite=None", "2", "MEDIUM", "SameSite=None CSRF exposure", "PASS"],
        ["TC-07", "session=abc; Domain=site.com; HttpOnly; SameSite=Lax", "3", "MEDIUM", "Secure missing (+2), Lax (+1)", "PASS"],
        ["TC-08", "session=abc; Domain=site.com; Secure; SameSite=Lax", "3", "MEDIUM", "HttpOnly missing (+2), Lax (+1)", "PASS"],
        ["TC-09", "session=abc; Domain=site.com; Secure", "4", "HIGH", "HttpOnly missing (+2), SameSite missing (+2)", "PASS"],
        ["TC-10", "session=abc; Domain=site.com; HttpOnly", "4", "HIGH", "Secure missing (+2), SameSite missing (+2)", "PASS"],
        ["TC-11", "session=abc; Domain=site.com; SameSite=Strict", "4", "HIGH", "Secure missing (+2), HttpOnly missing (+2)", "PASS"],
        ["TC-12", "session=abc; Domain=site.com; SameSite=Lax", "5", "HIGH", "Secure missing (+2), HttpOnly missing (+2), Lax (+1)", "PASS"],
        ["TC-13", "session=abc; Domain=site.com", "6", "HIGH", "Secure missing (+2), HttpOnly missing (+2), SameSite missing (+2)", "PASS"],
        ["TC-14", "session=abc; Domain=site.com; SameSite=None", "6", "HIGH", "All three critical protections missing/weak", "PASS"],
        ["TC-15", "=broken; Domain=site.com", "N/A", "REJECTED", "Validation rejection: Missing cookie name", "PASS"]
    ]
}
