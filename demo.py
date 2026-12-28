import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from agent import INITIAL, TECH, WAIT, run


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
        add("customers", i, f"Customer {i:02}", r.get("suppressed", False))
        old = None if i in WAIT else INITIAL[i].split()[1]
        if i in WAIT:
            add("waiting_list", i, WAIT.index(i) + 1, i in board.values())
        if old or i in board.values():
            add("visits", i, day, old, r["action"])
        if r["log"]:
            add("responses", i, 1, r["key"], r["reason"])
    for seat, i in board.items():
        tech, slot = seat.split()
        add("schedule", tech, day, slot, i)
    return statements


def main():
    rows, board = run()
    real = "--db" in sys.argv
    if real:
        import psycopg
        import pymongo

        client = pymongo.MongoClient(
            os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000
        )
        client.admin.command("ping")
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(Path("schema.sql").read_text())
            for stmt, args in sql_data(rows, board):
                conn.execute(stmt, args)
            schedule = conn.execute(Path("tomorrow.sql").read_text()).fetchall()
            assert len(schedule) == len(board)
            try:
                with conn.transaction():
                    conn.execute(
                        "INSERT INTO schedule SELECT tech,day,slot,(SELECT id FROM visits WHERE status='cancel' LIMIT 1) FROM schedule LIMIT 1"
                    )
            except psycopg.errors.UniqueViolation as exc:
                conflict = exc.diag.constraint_name
            else:
                raise RuntimeError("Duplicate booking accepted")
            sql = {
                "version": conn.execute("SHOW server_version").fetchone()[0],
                "tomorrow": [
                    f"{tech} {slot} · {name}" for tech, slot, name in schedule
                ],
                "duplicate rejected": conflict,
            }
            print(sql)
    else:
        import mongomock

        client = mongomock.MongoClient()
        print("Simulation • memory schedule + mongomock")
    calls = client.repairdesk.calls
    for r in rows:
        calls.replace_one({"_id": r["id"]}, dict(r, _id=r["id"]), upsert=True)
        print(r["id"], r["action"], r["reason"])
    queue = sorted(x["id"] for x in calls.find({"human": True}))
    print("Human queue", queue)
    if real and "--export" in sys.argv:
        doc = calls.find_one({"_id": 6})
        assert queue == sorted(r["id"] for r in rows if r["human"])
        assert doc["details"]["flag"] == "urgent"
        mongo = {
            "version": client.server_info()["version"],
            "query": "db.calls.find({human:true})",
            "ids": queue,
            "example": {k: doc[k] for k in ("_id", "text", "details", "reason")},
        }
        Path("evidence/database.json").write_text(
            json.dumps(dict(sql=sql, mongo=mongo), indent=2, ensure_ascii=False),
            encoding="utf8",
        )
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
