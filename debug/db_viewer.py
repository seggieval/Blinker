import os, sys, sqlite3, json

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.append(ROOT)

from core.database.db import DB_PATH

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

rows = cur.execute("SELECT * FROM listings ORDER BY id DESC").fetchall()

for r in rows:
    print(json.dumps(dict(r), indent=4))
    print("---")
