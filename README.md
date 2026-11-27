# CIPHER

**Cyber Intelligence, Protection, and Human-readable Event Response** is a local, defensive security-operations demonstration built with Python and Streamlit. It is designed for learning and school demonstrations—not for monitoring real infrastructure.

## What is included

- **Command Center:** reproducible simulated events, severity totals, incident counts, a severity chart, an activity timeline, and recent records.
- **Phishing Detector:** transparent checks for suspicious URL structure, look-alike brand names, nested subdomains, link shorteners, urgency wording, and unusual link patterns. Submitted links are never visited.
- **Log Analyzer:** validates local CSV data, detects repeated failures, frequent logins, high source event volume, and uncommon event types. An optional local Scikit-learn IsolationForest adds anomaly indicators when enough rows are available.
- **Network Monitor:** displays deterministic synthetic connection summaries using private example IP addresses. It does not scan or connect to a network.
- **AI Security Analyst:** provides plain-English explanations and recommended defensive actions using local rules. No external AI service is called.
- **Incident Center:** stores cases, status and priority changes, notes, and a timestamped history in SQLite.
- **Reports:** downloads event, incident, and (after log analysis) detection-result CSV files.

All dashboard and network records are simulated. Phishing and uploaded-log analysis run locally. Heuristic findings are indicators for review, not proof that a message is malicious or safe.

## Requirements

- Windows 10 or later
- Python 3.10 or later (Python 3.12 is a well-supported choice)
- Internet access only when installing the listed Python packages

## Install and run — Windows PowerShell

Open PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell prevents virtual-environment activation, either use the Command Prompt instructions below or run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit prints a local address (usually `http://localhost:8501`) to open in your browser. Stop the development server with **Ctrl+C** in the terminal.

## Install and run — Command Prompt

Open Command Prompt in this project folder:

```bat
py -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If the `py` launcher is unavailable, substitute `python` for `py` in the environment-creation command.

## Sample log CSV

Use the included [`data/example_logs.csv`](data/example_logs.csv) in **Log Analyzer**. It contains the required headers:

```text
timestamp,source_ip,event_type,username,status
```

The timestamp should be parseable by Pandas (ISO 8601 is recommended). Values in the other columns must be non-empty. The upload limit is 5 MB and 100,000 rows. Uploaded content is parsed as text data only; the application does not execute it. The example includes a small repeated-failure cluster to make defensive detections visible.

## Local data and privacy

- On the first application launch, CIPHER creates `data/cipher.db` automatically for incident records and history. The database is local to this project folder.
- The default dashboard events and network records are seeded, reproducible demonstration data. They are not live telemetry.
- No submitted URL is fetched, no external host is scanned, and no unknown host is contacted.
- Do not paste credentials, private messages, or sensitive personal information into a classroom demonstration.
- No API key is required. The analyst module contains a small environment-variable boundary for a possible future provider (`CIPHER_AI_API_KEY`); the current application never reads the key value into the UI and never makes an AI API request.

## Project layout

```text
app.py
requirements.txt
README.md
modules/
  __init__.py
  analyst.py
  analyst_page.py
  dashboard.py
  data_generator.py
  database.py
  incidents.py
  log_analyzer.py
  log_analyzer_page.py
  network.py
  network_page.py
  phishing.py
  phishing_page.py
  reports.py
  styles.py
data/
  example_logs.csv
  cipher.db              # created automatically at runtime
```

## Troubleshooting

- **`No module named streamlit` or another package:** activate `.venv` and run `python -m pip install -r requirements.txt` again.
- **Port 8501 is already in use:** start on another port with `python -m streamlit run app.py --server.port 8502`.
- **CSV rejected:** verify the exact required column names (case and surrounding whitespace are normalized), provide valid timestamps, and ensure the required values are not blank.
- **IsolationForest not run:** the detector needs at least 20 valid records. If Scikit-learn is unavailable, the deterministic rule-based checks still work and the page explains the fallback.
- **Resetting local incident data:** stop the application and remove only `data/cipher.db`; the database and its tables are recreated on the next launch. Export records first if they are needed.
