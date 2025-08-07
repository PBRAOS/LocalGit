import os
import hashlib
import sqlite3
import difflib
from datetime import datetime

DB_FILE = 'source_monitor.db'
SOURCE_DIR = '/Users/pbraimakis/PycharmProjects/tmp_TARGET'

def scan_and_store_changes():
    os.makedirs(SOURCE_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS source_files (
            path TEXT PRIMARY KEY,
            last_modified TEXT,
            hash TEXT,
            content TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS change_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT,
            timestamp TEXT,
            diff TEXT
        )
    """)
    for root, _, files in os.walk(SOURCE_DIR):
        for filename in files:
            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, SOURCE_DIR)
            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                file_hash = hashlib.sha256(content.encode()).hexdigest()
                mtime = datetime.fromtimestamp(os.path.getmtime(full_path)).isoformat()
                c.execute("SELECT hash, content FROM source_files WHERE path = ?", (rel_path,))
                row = c.fetchone()
                if row:
                    old_hash, old_content = row
                    if old_hash != file_hash:
                        diff = '\n'.join(difflib.unified_diff(old_content.splitlines(), content.splitlines(), fromfile='before', tofile='after', lineterm=''))
                        c.execute("INSERT INTO change_log (path, timestamp, diff) VALUES (?, ?, ?)", (rel_path, mtime, diff))
                        c.execute("UPDATE source_files SET last_modified = ?, hash = ?, content = ? WHERE path = ?", (mtime, file_hash, content, rel_path))
                else:
                    c.execute("INSERT INTO source_files (path, last_modified, hash, content) VALUES (?, ?, ?, ?)", (rel_path, mtime, file_hash, content))
                conn.commit()
            except Exception as e:
                print(f"Error processing {rel_path}: {e}")
    conn.close()
