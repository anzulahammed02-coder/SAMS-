# 🌾 Smart Agriculture Management System (SAMS)

![Python](https://img.shields.io/badge/python-3.11%2B%20(tested%20on%203.12)-blue) ![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b) ![SQLite](https://img.shields.io/badge/database-SQLite-003b57)

SAMS is a web-based farm-management dashboard built with **Python and Streamlit**. It brings sensor monitoring,
irrigation control, crop and yield tools, weather, finance and community features into one application, with
accounts, an admin area and a multilingual interface.

> **Important:** there is no physical IoT hardware. Sensor readings, most charts and (without an API key) the weather
> are **simulated demo data**. The "AI" features are rule-based calculators and heuristics, not trained models.
> See [What is real and what is simulated](#what-is-real-and-what-is-simulated).

## 📸 Screenshots

<table>
<tr><td width="50%" align="center"><img src="docs/screenshots/01-login.png" alt="Login, register and password reset"><br><sub><b>Login, register and password reset</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/02-home.png" alt="Home dashboard"><br><sub><b>Home dashboard</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/03-sensor-monitoring.png" alt="Sensor monitoring (simulated sensors)"><br><sub><b>Sensor monitoring (simulated sensors)</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/04-crop-recommendation.png" alt="Crop recommendation (rule-based)"><br><sub><b>Crop recommendation (rule-based)</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/05-ai-prediction.png" alt="AI prediction: yield, disease, price"><br><sub><b>AI prediction: yield, disease, price</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/06-automation-control.png" alt="Irrigation automation and control"><br><sub><b>Irrigation automation and control</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/07-irrigation.png" alt="Zones, schedules and rules"><br><sub><b>Zones, schedules and rules</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/08-weather.png" alt="Weather dashboard (demo data without API key)"><br><sub><b>Weather dashboard (demo data without API key)</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/09-profit-tracker.png" alt="Profit and cost tracker"><br><sub><b>Profit and cost tracker</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/10-disease-detection.png" alt="Plant disease screening (colour heuristic)"><br><sub><b>Plant disease screening (colour heuristic)</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/11-farm-map.png" alt="Interactive farm map"><br><sub><b>Interactive farm map</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/12-forum.png" alt="Farmer community forum"><br><sub><b>Farmer community forum</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/13-heat-maps.png" alt="Heat-map analytics"><br><sub><b>Heat-map analytics</b></sub></td><td width="50%" align="center"><img src="docs/screenshots/14-user-dashboard.png" alt="User profile and activity"><br><sub><b>User profile and activity</b></sub></td></tr>
<tr><td width="50%" align="center"><img src="docs/screenshots/15-admin-dashboard.png" alt="Admin dashboard (admins only)"><br><sub><b>Admin dashboard (admins only)</b></sub></td><td></td></tr>
</table>

*Screenshots show the real application running with simulated demo data. You can regenerate them with
`python -m scripts.take_screenshots` (see [Screenshots](#regenerating-the-screenshots)).*

## ✨ Features

| Area | What it does |
|---|---|
| **Accounts** | Register and log in (salted PBKDF2-SHA256 hashing), password reset by e-mailed one-time code, profile page, activity history, feedback form. Roles: `user` and `admin`. |
| **Admin dashboard** | Admin-only: user management (activate / deactivate / delete), feedback review, usage statistics. Access is verified against the database on every page load. |
| **Sensor monitoring** | Virtual sensors (temperature, humidity, soil moisture, light, pH, rainfall) stored in SQLite and charted with Plotly. |
| **Crop recommendation** | **Rule-based** weighted scoring of crop requirements against the conditions you enter (not machine learning). |
| **Irrigation & automation** | Manual and automatic pump control, zone control, schedules, automation rules and analytics. Actions are logged to SQLite. |
| **AI Prediction page** | Estimates crop yield, disease risk and price trends and stores the prediction history. |
| **Yield, resource & pest pages** | Formula and rule-based calculators and dashboards. |
| **Plant disease screening** | A **colour-statistics heuristic** on an uploaded photo. It is a demo, not a trained AI model. |
| **Algorithm benchmarking** | Compares 5 scikit-learn classifiers on generated data (admin only). |
| **Weather** | Simulated unless `OPENWEATHER_API_KEY` is set; the page always says which one you are seeing. |
| **Business tools** | Profit tracker, loan and tax calculators, insurance, invoices, inventory, tasks, team collaboration, marketplace. |
| **Monitoring demos** | Cold-chain, delivery tracking, drone footage, satellite imagery, time-lapse, 3D farm, heat maps. |
| **Community** | Farmer forum and alert/trigger system (SQLite). |
| **Languages** | English, Hindi, Tamil, Malayalam, Arabic. Coverage is **partial**: shared interface text plus some page-specific translations; everything else falls back to English. |
| **Reports** | PDF (invoices, knowledge guides) and CSV downloads. |

### What is real and what is simulated

* **Saved to SQLite:** user accounts, activity history, feedback, sensor readings and irrigation logs, AI-prediction history, yield-optimisation actions, forum posts, alerts and alert rules.
* **Kept in browser-session memory only** (lost on refresh or logout): Task Scheduler tasks, insurance policies and claims, Profit & Cost Tracker transactions. These pages show a notice.
* **Demo pages that store nothing:** inventory, invoices, team collaboration. These pages show a notice.
* **Generated / simulated data:** sensors, most analytics, drone / satellite / cold-chain / heat-map / quiz pages, weather without an API key.

> Based on a code review of database and session usage. Pages not named above were not individually verified.

## 🧱 Tech stack

Python, Streamlit, pandas, NumPy, scikit-learn, SciPy, Plotly, ReportLab, Pillow, SQLite. Versions: `requirements.txt` (ranges) and `requirements-lock.txt` (exact versions the tests ran with). The automated tests ran on Python 3.12 only.

## 🧩 How it works

```mermaid
flowchart LR
    B[Browser] --> H[Home.py]
    B --> P[pages/*.py<br>44 Streamlit pages]
    P --> G[utils/auth_guard.py<br>login + role check]
    G --> A[utils/auth_enhanced.py<br>users, roles, reset, throttling]
    P --> U[utils/*<br>database, ML helpers,<br>weather, PDF, i18n]
    A --> D[(smart_agriculture.db)]
    U --> D
    U --> S[(database/agriculture.db<br>sensor data)]
    U --> F[(data/smart_agriculture.db<br>forum + alerts)]
    A -. reset code .-> M[utils/mailer.py<br>SMTP or dev console]
```

* **Streamlit multipage app:** `Home.py` is the entry point; every file in `pages/` becomes a page in the sidebar.
* **Authentication:** the login page checks credentials in `utils/auth_enhanced.py`. Protected pages call `require_login()` from `utils/auth_guard.py`; the admin page calls `require_admin()`, which reads the user's role from the database each time.
* **Data:** three SQLite files (accounts and logs / sensors / forum and alerts). Their locations are anchored to the project folder.
* **Translations:** `utils/i18n.py` provides `t("key")`; `translations/` holds page-specific text.

## 🚀 Quick start on Windows

1. Install **Python 3.11 or newer** from <https://www.python.org/downloads/> (tick **"Add python.exe to PATH"**).
2. Download or clone this repository and open its folder.
3. Double-click **`setup_windows.bat`** (one time), then **`run_sams.bat`**. The app opens at <http://localhost:8501>.

Prefer the command line?

```bat
py -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
streamlit run Home.py
```

(PowerShell: use `venv\Scripts\Activate.ps1`; if it is blocked run `Set-ExecutionPolicy -Scope Process RemoteSigned` first.)
`pip install -r requirements-lock.txt` installs the exact versions the tests ran with.

### Your first administrator

There are **no default accounts or passwords**. Register in the app, then double-click **`make_admin.bat`** (or run
`python -m scripts.manage_admin promote --email you@example.com`). To create a brand-new admin instead:
`python -m scripts.manage_admin create --email you@example.com --name "Your Name"` (the password is typed at a hidden prompt).
The last remaining administrator can't be demoted, deactivated or deleted.

## ⚙️ Configuration (all optional)

Copy `.env.example` to `.env` (the setup script does this for you) and fill in only what you need. `.env` is git-ignored. Never commit real secrets.

| Variable | Purpose |
|---|---|
| `SAMS_SMTP_HOST`, `SAMS_SMTP_PORT`, `SAMS_SMTP_USER`, `SAMS_SMTP_PASSWORD`, `SAMS_SMTP_FROM`, `SAMS_APP_URL` | SMTP account used to e-mail password-reset codes. Without it, codes cannot be delivered. |
| `SAMS_DEV_MODE=1` | Development only: prints reset codes in the **terminal** running Streamlit (never in the browser). |
| `OPENWEATHER_API_KEY` | Live weather instead of labelled demo data. |
| `SAMS_REPORT_SMTP_PASSWORD` | Optional default SMTP password for the Email Reports page (kept in memory only). |
| `SAMS_DB_PATH`, `SAMS_DATA_ROOT` | Advanced: move the database / all data folders. |

## 🗄️ Database, backups and migration

* Main database: `smart_agriculture.db` in the project folder (plus `data/smart_agriculture.db` and `database/agriculture.db`). Start the app from the project folder, or use the `.bat` files.
* On start-up the app adds the `users.role` column. **A verified backup is written to `backups/` before any schema change** (SQLite backup API + integrity check + row counts); if the backup fails the migration stops and your data is untouched.
* Nothing is ever dropped; an incompatible legacy `users` table would be renamed, not deleted.
* Manual backup any time: double-click `backup_database.bat` (or `python -m scripts.manage_admin backup`). To restore, close the app and copy a file from `backups/` over `smart_agriculture.db`.
* Old password hashes keep working and are upgraded on the user's next login.

## 🔒 Security notes

* Password reset: a single-use code (valid 60 minutes, stored hashed) is **e-mailed**; the page never displays it and answers identically for registered and unregistered addresses. Failed logins, reset requests and code guesses are rate-limited.
* Every page except Home, Authentication and Language Settings requires login. Sessions of deactivated or deleted users are rejected.
* User-supplied text is HTML-escaped before it is placed into HTML.
* Never commit `.env`, databases or the `backups/` folder (all are in `.gitignore`).

## 🧪 Tests

Double-click `run_tests.bat` or run:

```bat
pip install -r requirements-dev.txt
python -m pytest tests -q
```

The tests use temporary databases only. An optional crawler clicks through every page looking for errors: `python -m tests.crawl`.

### Regenerating the screenshots

```bat
pip install playwright
python -m playwright install chromium
python -m scripts.take_screenshots
```

This starts the app on a spare port with a throw-away database and demo accounts, logs in through the real form and saves PNGs to `docs/screenshots/`. Add `--all` for a screenshot of every page.

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python and tick **Add python.exe to PATH**, or use `py` instead of `python`. |
| `'streamlit' is not recognized` | Activate the virtual environment first (`venv\Scripts\activate.bat`) or use `run_sams.bat`. |
| PowerShell says scripts are disabled | `Set-ExecutionPolicy -Scope Process RemoteSigned`, or use Command Prompt. |
| Port 8501 already in use | `streamlit run Home.py --server.port 8502` |
| "Please log in" on every page after refresh | Expected: Streamlit keeps the login only while the browser tab stays open. |
| Reset e-mail never arrives | Configure the `SAMS_SMTP_*` settings, or use `SAMS_DEV_MODE=1` and read the code in the terminal. |
| Weather shows "Demo data" | Set `OPENWEATHER_API_KEY`. |
| Packages fail to install | Check your internet connection; make sure Python is 3.11 or newer (`py --version`). |

## 📁 Project layout

```
Home.py                landing page            pages/         the Streamlit pages
utils/                 auth, DB, ML, helpers   templates/     secure page scaffold
translations/          page text (en + more)   scripts/       admin CLI, screenshot tool
tests/                 automated tests         docs/          screenshots, guides, audit status
.streamlit/config.toml dark theme              _archive/      quarantined unused modules
```

Publishing your own copy to GitHub? See [`docs/GITHUB_GUIDE.md`](docs/GITHUB_GUIDE.md). Audit details: [`docs/AUDIT_STATUS.md`](docs/AUDIT_STATUS.md).

## ⚠️ Known limitations

* Several business pages are demonstrations or session-only (listed above); there is no persistence layer for them yet.
* Login lasts only while the browser tab is open.
* Reset e-mail needs SMTP configuration; there is no in-app admin-assisted reset.
* The ML helpers in `utils/ml_utils.py` use synthetic or rule-derived data and are not validated models.
* Translations are partial; non-English users will still see some English text.
* Page file names contain spaces and `&`; they were kept to avoid breaking existing URLs.

## 🎓 Project context

Developed as an MCA Final Year Project, Nehru College of Management, Bharathiar University, Coimbatore (2024-2026).
