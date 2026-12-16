"""Publish house footprints/symbols and revise old workspace components onto them,
with the same eda-agent Altium 365 client and operations as the MCP tools
(altium365_publish_library_file, altium365_update_library_file,
altium365_set_component_parameters, altium365_set_component_links).

usage: python revise.py plan.json [--send]
plan = {workspace, symbol_folder, footprint_folder,
        footprints: [{name, file, mode: publish|update|reuse, item_id?, note?}],
        parts: [{component_name, component_id, mpn, des, symbol_name, symbol_file,
                 footprint, note}]}
State is kept in plan.json.state.json so a rerun continues where it stopped.
"""
import json, sys, time
from pathlib import Path
from eda_agent.altium365 import (Altium365Session, Altium365Error, publish_operation,
                                 update_operation, parameters_operation,
                                 component_link_operation, reported_errors)

plan_path = Path(sys.argv[1]); send = "--send" in sys.argv
plan = json.loads(plan_path.read_text())
state_path = Path(str(plan_path) + ".state.json")
state = json.loads(state_path.read_text()) if state_path.exists() else {"fp": {}, "sym": {}, "parts": {}}
ws = plan["workspace"]
s = Altium365Session()
Q = 'desLibrary(workspaceUrl:"%s")' % ws


def save():
    state_path.write_text(json.dumps(state, indent=1))


def item_exists(kind, name):
    field = "symbols" if kind == "symbol" else "footprints"
    d = s.read("{%s{%s(first:20,where:{name:{contains:%s}}){nodes{name id}}}}"
               % (Q, field, json.dumps(name)))
    return [n for n in d["desLibrary"][field]["nodes"] if n["name"].rsplit("-", 1)[0] == name]


def publish(kind, folder, name, path):
    field, id_field, op = publish_operation(kind)
    values = {"fileId": s.upload_file(Path(path)), "relativePath": "Released/" + Path(path).name,
              "folderId": folder, "ws": ws, "name": name}
    data = s.run_change(op, values)
    made = (data.get(field) or {}).get(id_field)
    errs = reported_errors(data, field)
    if errs or not made:
        raise Altium365Error(f"{field}: " + "; ".join(errs or ["no id"]))
    return made


def update(kind, item_id, path, note):
    field, op = update_operation(kind)
    values = {"id": item_id, "fileId": s.upload_file(Path(path)),
              "relativePath": "Released/" + Path(path).name, "note": note or None}
    data = s.run_change(op, values)
    made = (data.get(field) or {}).get("id")
    errs = reported_errors(data, field)
    if errs or not made:
        raise Altium365Error(f"{field}: " + "; ".join(errs or ["no id"]))
    return made


def link(action, cid, iid, idx=None):
    name, op = component_link_operation(action, cid, iid, idx)
    errs = reported_errors(s.run_change(op), name)
    if errs:
        raise Altium365Error(name + ": " + "; ".join(errs))


def component(cid):
    d = s.read('{desComponentById(id:%s){name comment revision{details{lifeCycleState{name}}} '
               'details{parameters{name value} symbols{name id} footprints{name id}}}}' % json.dumps(cid))
    return d["desComponentById"]


# footprints
for fp in plan["footprints"]:
    n = fp["name"]
    if n in state["fp"]:
        continue
    try:
        if fp["mode"] == "reuse":
            state["fp"][n] = {"id": fp["item_id"], "how": "reuse"}
        elif fp["mode"] == "update":
            if not send:
                print("DRY update footprint", n, fp["item_id"]); continue
            state["fp"][n] = {"id": update("footprint", fp["item_id"], fp["file"], fp.get("note", "")), "how": "update"}
        else:
            ex = item_exists("footprint", n)
            if ex:
                raise Altium365Error(f"footprint {n} already exists: {[e['name'] for e in ex]}")
            if not send:
                print("DRY publish footprint", n); continue
            state["fp"][n] = {"id": publish("footprint", plan["footprint_folder"], n, fp["file"]), "how": "publish"}
        print("FP", n, state["fp"][n], flush=True)
    except Exception as e:
        print("FP-FAIL", n, e, flush=True); state["fp"][n + "#error"] = str(e)
    save()

# parts
for p in plan["parts"]:
    key = p["component_name"]
    st = state["parts"].setdefault(key, {})
    try:
        if st.get("done"):
            continue
        fpid = (state["fp"].get(p["footprint"]) or {}).get("id")
        if not fpid:
            raise Altium365Error("footprint %s not available" % p["footprint"])
        if "sym" not in st:
            ex = item_exists("symbol", p["symbol_name"])
            if ex:
                raise Altium365Error(f"symbol {p['symbol_name']} already exists: {[e['name'] for e in ex]}")
            if not send:
                print("DRY", key, p["mpn"], "symbol", p["symbol_name"], "fp", p["footprint"]); continue
            st["sym"] = publish("symbol", plan["symbol_folder"], p["symbol_name"], p["symbol_file"]); save()
        old = component(p["component_id"])
        if "old_fps" not in st:
            st["old_fps"] = [f["id"] for f in old["details"]["footprints"]]; save()
        if "new_id" not in st:
            op = parameters_operation(p["component_id"],
                                      [{"name": "MPN", "value": p["mpn"]}, {"name": "DES", "value": p["des"]}],
                                      p.get("note", "House-standard rebuild from datasheet"), True)
            data = s.run_change(op)
            nid = (data.get("desUpdateComponentRevisionParameters") or {}).get("componentId")
            if not nid:
                raise Altium365Error("no new component id")
            st["new_id"] = nid; save()
        if not st.get("symbol_linked"):
            link("set_symbol", st["new_id"], st["sym"]); st["symbol_linked"] = True; save()
        if not st.get("fp_added"):
            if fpid not in st["old_fps"]:
                link("add_footprint", st["new_id"], fpid, 0)
            st["fp_added"] = True; save()
        for oid in st["old_fps"]:
            if oid != fpid and oid not in st.setdefault("removed", []):
                link("remove_footprint", st["new_id"], oid); st["removed"].append(oid); save()
        c = component(st["new_id"])
        params = {x["name"]: x["value"] for x in c["details"]["parameters"]}
        ok = (params == {"MPN": p["mpn"], "DES": p["des"]}
              and [x["id"] for x in c["details"]["symbols"]] == [st["sym"]]
              and [x["id"] for x in c["details"]["footprints"]] == [fpid])
        st["readback"] = {"name": c["name"], "params": params,
                          "symbols": [x["name"] for x in c["details"]["symbols"]],
                          "footprints": [x["name"] for x in c["details"]["footprints"]]}
        st["done"] = ok
        if not ok:
            st["error"] = "read-back mismatch"
        print("PART", key, "ok" if ok else "MISMATCH", st["readback"], flush=True)
    except Exception as e:
        st["error"] = str(e); print("PART-FAIL", key, e, flush=True)
    save()
    time.sleep(0.2)
print("done", sum(1 for v in state["parts"].values() if v.get("done")), "of", len(plan["parts"]))
