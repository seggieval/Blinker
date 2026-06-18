from core.database.db import get_conn

with get_conn() as conn:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM listings;")
    count = cur.fetchone()[0]
    print("Listings in DB:", count)

    cur.execute("SELECT url FROM listings LIMIT 5;")
    rows = cur.fetchall()
    print("Sample URLs:", rows)
