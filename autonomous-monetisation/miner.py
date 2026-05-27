#!/usr/bin/env python3
"""
Miner — Autonomous Monetisation Pipeline (Stage 2)
"""

import os
import json
import csv
from pathlib import Path
from datetime import datetime
import hashlib

CONFIG_PATH = Path.home() / ".hermes" / "monetisation-config.json"
VAULT_PATH = Path.home() / ".hermes" / "ip-vault"
INVENTORY_CSV = Path.home() / ".hermes" / "inventory.csv"
LOG_FILE = Path.home() / ".hermes" / "miner-runs.log"

IGNORE_DIRS = {
    "node_modules", ".git", ".next", "dist", "build", "__pycache__",
    ".venv", "venv", ".env", "target", "out"
}

IGNORE_FILES = {".env", ".key", ".pem", "secrets", "credentials"}

SENSITIVE_KEYWORDS = ["client", "apacai", "hackathon", "private", "confidential"]


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


def is_sensitive(path: Path) -> bool:
    path_str = str(path).lower()
    return any(kw in path_str for kw in SENSITIVE_KEYWORDS)


def should_skip(path: Path, not_my_work: list) -> bool:
    if any(part in IGNORE_DIRS for part in path.parts):
        return True
    if path.name in IGNORE_FILES:
        return True
    if is_sensitive(path):
        return True
    if str(path) in not_my_work or any(str(path).startswith(nmw) for nmw in not_my_work):
        return True
    return False


def chunk_file(path: Path, test_mode=False) -> list[dict]:
    """Improved chunking with section awareness"""
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return []

    chunks = []
    lines = content.splitlines()

    current_chunk = []
    chunk_size = 25 if test_mode else 40

    for line in lines:
        current_chunk.append(line)

        # Better chunking triggers
        if (len(current_chunk) >= chunk_size or
            line.strip().startswith(("# ", "## ", "def ", "class ", "function "))):

            if len(current_chunk) > 3:
                chunks.append("\n".join(current_chunk))
            current_chunk = []

    if len(current_chunk) > 3:
        chunks.append("\n".join(current_chunk))

    return [{"text": c, "source": str(path)} for c in chunks]


def run_miner(test_mode=False, max_dirs=None):
    config = load_config()
    my_work = config.get("my_work", [])
    not_my_work = config.get("not_my_work", [])

    if max_dirs:
        my_work = my_work[:max_dirs]

    VAULT_PATH.mkdir(parents=True, exist_ok=True)

    inventory = []
    total_files = 0

    for idx, top in enumerate(my_work, 1):
        base = Path("/home/ae/AE") / top
        if not base.exists():
            continue

        print(f"[{idx}/{len(my_work)}] Scanning: {top}")

        for root, dirs, files in os.walk(base):
            root_path = Path(root)
            if should_skip(root_path, not_my_work):
                dirs[:] = []
                continue

            for file in files:
                file_path = root_path / file
                if should_skip(file_path, not_my_work):
                    continue
                if file_path.suffix in {".png", ".jpg", ".jpeg", ".gif", ".mp4", ".zip"}:
                    continue

                chunks = chunk_file(file_path, test_mode=test_mode)
                for chunk in chunks:
                    chunk_id = hashlib.md5(chunk["text"].encode()).hexdigest()[:12]
                    inventory.append({
                        "id": chunk_id,
                        "source_path": chunk["source"],
                        "medium": "code" if file_path.suffix in {".py", ".js", ".ts", ".tsx", ".md"} else "text",
                        "recency": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                        "text_preview": chunk["text"][:200].replace("\n", " "),
                    })
                total_files += 1

    # Write inventory
    if inventory:
        with open(INVENTORY_CSV, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=inventory[0].keys())
            writer.writeheader()
            writer.writerows(inventory)

    # Log run
    with open(LOG_FILE, "a") as log:
        log.write(f"{datetime.now().isoformat()} | Files: {total_files} | Chunks: {len(inventory)} | Test={test_mode}\n")

    print(f"\nMiner complete. {len(inventory)} chunks indexed.")
    print(f"Inventory saved to {INVENTORY_CSV}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Run in test mode (smaller chunks, limited scope)")
    parser.add_argument("--max-dirs", type=int, default=None, help="Limit number of top-level directories to scan")
    args = parser.parse_args()

    run_miner(test_mode=args.test, max_dirs=args.max_dirs)