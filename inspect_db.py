import sqlite3

p = r"backend\instance\app.db"
con = sqlite3.connect(p)
cur = con.cursor()

print("DB:", p)

tabs = [r[0] for r in cur.execute("select name from sqlite_master where type='table'").fetchall()]
print("Tables:", tabs)

for t in tabs:
    cols = [r[1] for r in cur.execute(f"pragma table_info({t})").fetchall()]
    email_cols = [c for c in cols if "mail" in c.lower()]
    if email_cols:
        c = email_cols[0]
        rows = cur.execute(f"select {c} from {t}").fetchall()
        print(f"\nTable {t} - col {c} - emails:", [r[0] for r in rows])

con.close()