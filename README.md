# LogLens – Smart Log Analyzer

LogLens is a Python web application for uploading, parsing, exploring and summarizing application log files. It provides a dashboard for log-level distribution, timestamp trends, keyword frequency, searchable entries, CSV export and saved analysis history.

## Features

- Upload `.log` and `.txt` files (UTF-8, maximum 5 MB)
- Parse DEBUG, INFO, WARNING, WARN, ERROR and CRITICAL levels
- Handle unrecognized lines without crashing
- Dashboard metrics and interactive Plotly charts
- Search and filter log entries
- Export filtered entries to CSV
- Save analysis summaries in SQLite
- Application activity and error logging
- Demo log and downloadable sample file

## Tech stack

- Python 3.10+
- Streamlit
- Pandas
- Plotly
- SQLite (Python standard library)

## Application Screenshots

### 1. Overview Dashboard

![LogLens Overview](screenshots/overview.png)

### 2. Log Explorer

![LogLens Log Explorer](screenshots/log_explorer.png)

### 3. Analysis History

![LogLens Analysis History](screenshots/analysis_history.png)

## Project structure

```text
LogLens/
├── .devcontainer/
│   └── devcontainer.json
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── parser.py
│   ├── analyzer.py
│   ├── database.py
│   └── utils.py
├── data/
│   └── .gitkeep
├── logs/
│   └── .gitkeep
├── screenshots/
│   ├── overview.png
│   ├── log_explorer.png
│   └── analysis_history.png
├── LICENSE
├── sample_application.log
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup and run (Windows PowerShell)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\activate
   ```

4. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

5. Start the application:

   ```powershell
   py -m streamlit run app/main.py
   ```

6. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## How to use

1. Upload a UTF-8 `.log` or `.txt` file in the sidebar, or select **Load demo log**.
2. Review total lines, errors, critical events, warnings and unparsed lines.
3. Use **Overview** to inspect charts and frequent terms.
4. Open **Log Explorer** to filter by level or search by keyword.
5. Export filtered entries as CSV.
6. Select **Save this analysis to history** to store a summary in SQLite.
7. Open **Analysis History** to review saved runs.

## Database schema

SQLite creates `data/loglens.db` automatically. The `analyses` table contains:

| Column | Type | Description |
|---|---|---|
| id | INTEGER PRIMARY KEY | Unique analysis ID |
| filename | TEXT | Uploaded file name |
| analyzed_at | TEXT | Local analysis timestamp |
| total_lines | INTEGER | Number of lines processed |
| error_count | INTEGER | ERROR count |
| critical_count | INTEGER | CRITICAL count |
| warning_count | INTEGER | WARNING count |
| unparsed_count | INTEGER | Lines not matching supported formats |
| level_counts | TEXT | JSON object containing level totals |

## Supported log formats

Example with timestamp and logger:

```text
2026-12-04 09:03:18 - payment - ERROR - Payment gateway connection timeout
```

Example with ISO timestamp:

```text
2026-12-04T09:03:18Z ERROR [payment] Payment gateway connection timeout
```

Example with level only:

```text
ERROR: Payment gateway connection timeout
```

Other lines are retained as `UNPARSED` so no source line is silently discarded.

## Notes and limitations

- Parsing uses a set of common log patterns; custom formats may appear as `UNPARSED`.
- The app analyzes uploaded text locally in the running application; it does not connect to external servers or automatically monitor production systems.
- Timestamp parsing currently targets common ISO-like formats.
- For public deployment, review privacy requirements before uploading sensitive logs. Do not upload credentials, tokens, personal data or confidential production logs.

## Future enhancements

- Custom parser patterns
- Date-range filters
- Error grouping and alert rules
- Authentication for multi-user deployments
- Automated monitoring of a configured log directory

## License

This project is licensed under the MIT License.  
See the [LICENSE](LICENSE) file for details.
