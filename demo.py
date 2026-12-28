from agent import run, TECH, WAIT, ORDER, SLOTS
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import os, json, sys


def sql_data(rows, board):
    day = (
        datetime.now(ZoneInfo("Asia/Kolkata")).date() + timedelta(days=1)
    ).isoformat()
    statements = []

    def add(table, *args):
        statements.append(
            (f"INSERT INTO {table} VALUES (" + ",".join(["%s"] * len(args)) + ")", args)
        )

    for tech in TECH:
        add("technicians", tech)
    for r in rows:
        i = r["id"]
        add("customers", i, f"Customer {i:02}", r["action"] == "suppress")
        old = None if i in WAIT else SLOTS[ORDER.index(i) // 3]
        if i in WAIT:
            add("waiting_list", i, WAIT.index(i) + 1, i in board.values())
        if old or i in board.values():
            add("visits", i, day, old, r["action"])
        add("responses", i, 1, r["key"], r["reason"])
    for seat, i in board.items():
        tech, slot = seat.split()
        add("schedule", tech, day, slot, i)
    return statements


def main():
    rows, board = run()
    real = "--db" in sys.argv
    if real:
        import psycopg, pymongo

        client = pymongo.MongoClient(
            os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000
        )
        client.admin.command("ping")
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(Path("schema.sql").read_text())
            for stmt, args in sql_data(rows, board):
                conn.execute(stmt, args)
            print(conn.execute(Path("tomorrow.sql").read_text()).fetchall())
    else:
        import mongomock

        client = mongomock.MongoClient()
        print("Simulation • memory schedule + mongomock")
    calls = client.repairdesk.calls
    for r in rows:
        calls.replace_one({"_id": r["id"]}, dict(r, _id=r["id"]), upsert=True)
        print(r["id"], r["action"], r["reason"])
    print("Human queue", [x["id"] for x in calls.find({"human": True})])
    print("Schedule", board)
    if "--export" in sys.argv:
        for name, obj in [
            ("calls", rows),
            ("board", board),
            ("document", calls.find_one({"_id": 6})),
            ("statements", sql_data(rows, board)),
        ]:
            Path("evidence/" + name + ".json").write_text(
                json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8"
            )


if __name__ == "__main__":
    main()
