"""
Generate README screenshots of the REAL running app (Windows / macOS / Linux).

One-time setup (inside your activated venv):
    pip install playwright
    python -m playwright install chromium

Then, from the project folder:
    python -m scripts.take_screenshots                    # the curated README set -> docs/screenshots/
    python -m scripts.take_screenshots --all              # every page (useful for a visual check)
    python -m scripts.take_screenshots --out C:\\temp\\shots

What it does: creates a THROW-AWAY database in a temp folder (your real data is never touched), seeds a demo
user and a demo administrator, starts Streamlit on a free port, logs in through the real login form and
visits pages by clicking the sidebar (so the login session is kept), saving one PNG per page.
"""
import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

DEMO_USER = ("demo.farmer@example.com", "Demo#Farm2026", "Demo Farmer")
DEMO_ADMIN = ("demo.admin@example.com", "Demo#Admin2026", "Demo Admin")

# (output file name, page file, wait seconds, is_admin_only)
CURATED = [
    ("01-login", "pages/0_Authentication.py", 2.5, False),          # captured before logging in
    ("02-home", "Home.py", 3, False),
    ("03-sensor-monitoring", "pages/1_Sensor_Data_Monitoring.py", 4, False),
    ("04-crop-recommendation", "pages/3_Crop_Recommendation.py", 3, False),
    ("05-ai-prediction", "pages/2_AI_Prediction_System.py", 3, False),
    ("06-automation-control", "pages/4_Automation_Control.py", 3, False),
    ("07-irrigation", "pages/automated_irrigation.py", 3, False),
    ("08-weather", "pages/8_Weather_Dashboard.py", 4, False),
    ("09-profit-tracker", "pages/9_Profit_Cost_Tracker.py", 3, False),
    ("10-disease-detection", "pages/13_Disease_Detection_Image.py", 3, False),
    ("11-farm-map", "pages/14_Interactive_Farm_Map.py", 4, False),
    ("12-forum", "pages/farmer_community_forum.py", 3, False),
    ("13-heat-maps", "pages/heat_maps.py", 3, False),
    ("14-user-dashboard", "pages/User_Dashboard.py", 3, False),
    ("15-admin-dashboard", "pages/7_Admin_Dashboard.py", 4, True),
]


def url_path(page_file: str) -> str:
    """Streamlit's URL for a pages/ file: number prefix removed, spaces -> underscores."""
    name = os.path.basename(page_file)[:-3]
    return re.sub(r"^\d+_", "", name).replace(" ", "_")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def seed(data_root: str):
    os.environ["SAMS_DATA_ROOT"] = data_root
    os.environ["SAMS_DB_PATH"] = os.path.join(data_root, "smart_agriculture.db")
    from utils.auth_enhanced import UserAuthManager
    m = UserAuthManager()
    for email, pw, name in (DEMO_USER, DEMO_ADMIN):
        ok, msg = m.register_user(email, pw, pw, name)
        if not ok:
            raise SystemExit(f"could not create demo account: {msg}")
    m.set_user_role_by_email(DEMO_ADMIN[0], "admin")


def start_server(port: int, data_root: str):
    env = {**os.environ, "SAMS_DATA_ROOT": data_root, "SAMS_DB_PATH": os.path.join(data_root, "smart_agriculture.db")}
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "Home.py", "--server.headless", "true",
         "--server.port", str(port), "--browser.gatherUsageStats", "false", "--server.fileWatcherType", "none"],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(90):
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=2).read() == b"ok":
                return proc
        except Exception:
            time.sleep(1)
    proc.terminate()
    raise SystemExit("Streamlit did not start")


def settle(page, seconds):
    try:
        page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached", timeout=20000)
    except Exception:
        pass
    time.sleep(seconds)


def login(page, base, creds):
    page.goto(f"{base}/Authentication")
    settle(page, 2.5)
    page.get_by_label(re.compile("Email")).first.fill(creds[0])
    page.get_by_label(re.compile("Password")).first.fill(creds[1])
    page.get_by_role("button", name=re.compile("Login")).first.click()
    settle(page, 3)


def open_via_sidebar(page, page_file):
    """Navigate inside the SPA (keeps the login session)."""
    if page_file == "Home.py":
        sel = '[data-testid="stSidebarNav"] a[href$="/"], [data-testid="stSidebarNav"] a:has-text("Home")'
    else:
        sel = f'[data-testid="stSidebarNav"] a[href$="/{url_path(page_file)}"]'
    link = page.locator(sel).first
    if not link.is_visible():                      # Streamlit folds long sidebars behind "Show N more"
        more = page.get_by_text(re.compile(r"(Show|View) (\d+ )?more")).first
        if more.count() and more.is_visible():
            more.click()
            time.sleep(0.5)
    link.scroll_into_view_if_needed(timeout=8000)
    link.click(timeout=8000)


def run(out_dir, everything, page_slice=""):
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True)
    data_root = tempfile.mkdtemp(prefix="sams_shots_")
    seed(data_root)
    port = free_port()
    proc = start_server(port, data_root)
    base = f"http://127.0.0.1:{port}"
    targets = CURATED
    if everything:
        pages = sorted(f for f in os.listdir(os.path.join(ROOT, "pages")) if f.endswith(".py"))
        admin_only = {"7_Admin_Dashboard.py", "18_Algorithm_Benchmarking.py"}
        targets = [(f"all-{os.path.basename(p)[:-3].replace(' ', '_')}", f"pages/{p}", 3, p in admin_only) for p in pages]
        targets.insert(0, ("all-Home", "Home.py", 3, False))
        if page_slice:
            a_, b_ = (int(x) if x else None for x in page_slice.split(":"))
            targets = targets[a_:b_]
    saved, failed = [], []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for as_admin in (False, True):
                ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
                page = ctx.new_page()
                if not as_admin and not everything:           # login screen before authenticating
                    page.goto(f"{base}/Authentication"); settle(page, 2.5)
                    page.screenshot(path=os.path.join(out_dir, "01-login.png")); saved.append("01-login.png")
                login(page, base, DEMO_ADMIN if as_admin else DEMO_USER)
                for name, page_file, wait, admin_only in targets:
                    if name == "01-login" or admin_only != as_admin:
                        continue
                    try:
                        open_via_sidebar(page, page_file)
                        settle(page, wait)
                        page.screenshot(path=os.path.join(out_dir, name + ".png"))
                        saved.append(name + ".png")
                    except Exception as exc:
                        failed.append((name, str(exc).splitlines()[0][:100]))
                ctx.close()
            browser.close()
    finally:
        proc.terminate()
        shutil.rmtree(data_root, ignore_errors=True)
    print(f"saved {len(saved)} screenshot(s) to {out_dir}")
    for n, why in failed:
        print(f"  FAILED {n}: {why}")
    return 0 if not failed else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Create README screenshots of the running app")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "screenshots"))
    ap.add_argument("--all", action="store_true", help="screenshot every page")
    ap.add_argument("--slice", default="", help="with --all: only pages a:b of the list, e.g. 0:10")
    a = ap.parse_args()
    sys.exit(run(a.out, a.all, a.slice))
