from agent import MENU, ASK, graph
import json

board = {}
for i in range(101, 111):
    print(MENU)
    k = input("Key (blank for silence, q to exit) > ").strip() or None
    if k == "q":
        break
    t = input(ASK + "\n> ") if k in ("1", "3") else ""
    result = graph.invoke(dict(id=i, key=k, text=t, board=board))
    board = result["board"]
    print(json.dumps(result, indent=2, ensure_ascii=False))
