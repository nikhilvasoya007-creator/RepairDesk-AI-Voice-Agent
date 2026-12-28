import os
from dotenv import load_dotenv

load_dotenv()
if not os.getenv("LANGSMITH_API_KEY"):
    raise SystemExit("Set LANGSMITH_API_KEY in .env first.")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ.setdefault("LANGSMITH_PROJECT", "RepairDesk")
from agent import visit
from langsmith import traceable, Client
from langchain_core.tracers.langchain import wait_for_all_tracers
from uuid import uuid4


@traceable(name="Mock dispatch")
def dispatch(simulate_failure):
    state = visit(9, {})
    if state["action"] != "book":
        raise ValueError("No booking")
    if simulate_failure:
        raise TimeoutError("Injected fault: mock dispatch timed out")
    return state


client = Client()
for failure in [False, True]:
    uid = uuid4()
    try:
        dispatch(failure, langsmith_extra={"run_id": uid})
    except TimeoutError as e:
        print(e)
    wait_for_all_tracers()
    print("Failure" if failure else "Success", uid)
    if "--share" in __import__("sys").argv:
        import time

        for attempt in range(6):
            try:
                record = client.read_run(uid)
                if record.end_time and bool(record.error) == failure:
                    break
            except Exception:
                pass
            time.sleep(2)
        else:
            raise RuntimeError("Check trace status in LangSmith before sharing.")
        print(client.share_run(uid))
