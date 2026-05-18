"""
pricing_tracker/scheduler.py
Provides run_spider() and start_background_scheduler() for server.py
"""

import json
import os
import threading
import datetime
import subprocess
import sys
from pathlib import Path

# ── paths ─────────────────────────────────────────────────────────────────────

BASE_DIR    = Path(__file__).parent       # .../pricing_tracker/
DATA_DIR    = BASE_DIR / "data"           # .../pricing_tracker/data/
STATUS_FILE = DATA_DIR / "_scrape_status.json"

ALL_TOOLS = [
    "hubspot", "salesforce", "zoho", "pipedrive", "freshsales",
    "mailchimp", "activecampaign", "brevo", "jira", "asana",
    "notion", "zapier", "make"
]

# ── status helpers ─────────────────────────────────────────────────────────────

def _write_status(status: str, details: dict = None):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "status":     status,
        "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        **(details or {})
    }
    STATUS_FILE.write_text(json.dumps(payload, indent=2))

# ── subprocess runner ─────────────────────────────────────────────────────────

def _run_spider_subprocess(tool: str, out_file: Path):
    """
    Run a single Scrapy spider in a subprocess.
    cwd = BASE_DIR (pricing_tracker/) where scrapy.cfg lives.
    SCRAPY_SETTINGS_MODULE is set explicitly so the inner package is found.
    """
    env = dict(os.environ)
    env["SCRAPY_SETTINGS_MODULE"] = "pricing_tracker.settings"

    cmd = [
        sys.executable, "-m", "scrapy", "crawl", tool,
        "-o", str(out_file),
        "--set", "LOG_LEVEL=ERROR",
        "--set", f"FEEDS={json.dumps({str(out_file): {'format': 'json', 'overwrite': True}})}",
    ]

    result = subprocess.run(
        cmd,
        cwd=str(BASE_DIR),      # pricing_tracker/ — where scrapy.cfg is
        env=env,
        capture_output=True,
        text=True,
        timeout=120
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr[-500:] if result.stderr else "Unknown error")

# ── core runner ───────────────────────────────────────────────────────────────

def run_spider(tools=None):
    tools_to_run = tools if tools else ALL_TOOLS
    _write_status("running", {"tools": tools_to_run})
    print(f"[Scheduler] Starting scrape for: {tools_to_run}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results = {}
    errors  = {}

    for tool in tools_to_run:
        out_file = DATA_DIR / f"{tool}.json"
        try:
            _run_spider_subprocess(tool, out_file)
            results[tool] = "ok"
            print(f"[Scheduler] ✓ {tool}")
        except Exception as e:
            errors[tool] = str(e)
            print(f"[Scheduler] ✗ {tool}: {e}")

    status = "done" if not errors else ("partial" if results else "failed")
    _write_status(status, {"results": results, "errors": errors})
    print(f"[Scheduler] Scrape complete — status: {status}")

# ── background scheduler ──────────────────────────────────────────────────────

_scheduler_thread = None
_stop_event       = threading.Event()
SCHEDULE_INTERVAL_HOURS = 24


def start_background_scheduler():
    global _scheduler_thread

    def _loop():
        print(f"[Scheduler] Background scheduler started — interval: {SCHEDULE_INTERVAL_HOURS}h")
        while not _stop_event.is_set():
            try:
                run_spider(None)
            except Exception as e:
                print(f"[Scheduler] Loop error: {e}")
                _write_status("error", {"error": str(e)})
            _stop_event.wait(timeout=SCHEDULE_INTERVAL_HOURS * 3600)

    _scheduler_thread = threading.Thread(target=_loop, daemon=True, name="PricingScheduler")
    _scheduler_thread.start()


def stop_background_scheduler():
    _stop_event.set()