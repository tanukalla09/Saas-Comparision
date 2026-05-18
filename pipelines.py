# pricing_tracker/pipelines.py
import json
import os
from pathlib import Path
from datetime import datetime

DATA_DIR = Path(__file__).parent / "data"

class JsonFilePipeline:
    def open_spider(self, spider):
        DATA_DIR.mkdir(exist_ok=True)

    def process_item(self, item, spider):
        tool   = item.get("tool", "unknown").lower().replace(" ", "_")
        path   = DATA_DIR / f"{tool}.json"

        # Load existing data
        existing = []
        if path.exists():
            try:
                existing = json.loads(path.read_text())
                if not isinstance(existing, list):
                    existing = [existing]
            except Exception:
                existing = []

        # Add timestamp
        item["scraped_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Replace plans for this tool (keep it fresh)
        path.write_text(json.dumps([dict(item)], indent=2))

        print(f"[Pipeline] ✅ Saved {tool}.json — {item.get('plan_count', '?')} plans")
        return item