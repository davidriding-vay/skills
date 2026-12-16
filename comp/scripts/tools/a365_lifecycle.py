"""Move many workspace items through one life-cycle transition, using the
eda-agent Altium 365 client (same route as altium365_set_life_cycle_state).
usage: python lifecycle.py items.json transition_id kind [--send]"""
import json, sys, time
from eda_agent.altium365 import Altium365Session, life_cycle_operation, reported_errors
items = json.load(open(sys.argv[1])); tid = sys.argv[2]; kind = sys.argv[3]
send = "--send" in sys.argv
s = Altium365Session()
out = []
for it in items:
    name, op = life_cycle_operation(kind, it["item_id"], tid, it.get("comment", ""))
    if not send:
        print("DRY", it.get("name"), op[:160]); continue
    try:
        data = s.run_change(op)
        errs = reported_errors(data, name)
        out.append({"name": it.get("name"), "ok": not errs, "errors": errs})
    except Exception as e:
        out.append({"name": it.get("name"), "ok": False, "errors": [str(e)]})
    print(out[-1], flush=True)
    time.sleep(0.3)
json.dump(out, open(sys.argv[1] + ".result.json", "w"), indent=0)
print("done", sum(o["ok"] for o in out), "ok of", len(out))
