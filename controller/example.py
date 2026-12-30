"""Fictional host and service contracts. No store, accounts, posting or scheduler."""
from copy import deepcopy
from pathlib import Path
import json
import runpy

core = runpy.run_path(str(Path(__file__).with_name("beacon.py")))
ROOT, pulse, wake = (core[k] for k in ("ROOT", "pulse", "wake"))


def batch():
    jobs = {}

    def add(key, parent, role, source, *needs):
        jobs[key] = dict(parent=parent, executor=role, output=key+"-draft",
                         test=key+"-check", source=source, needs=list(needs))

    add("batch", "order", "treasures", "lot-2")
    add("card", "batch", "card-service", "item-1")
    add("copy", "card", "copywriter", "item-1")
    add("brief", "card", "art-director", "item-1", "copy")
    add("art", "card", "designer", "photo-1", "brief")
    add("promo", "batch", "content-factory", "photo-1", "card")
    add("placement", "batch", "publication-factory", "listing-3")
    add("facebook", "placement", "facebook-editor", "listing-3", "card", "promo")
    return dict(project_id="shop", work_id="order", event_id="arrival", run_id="run1",
                source_revision="r1", owner="shop-team", trigger="manual", jobs=jobs)


def fixture(r):
    # Only fictional fixtures derive policy from the request. Real grants are independent.
    roles, grants, shares = {}, {}, []
    parents = {j["parent"] for j in r["jobs"].values()}
    for key, job in r["jobs"].items():
        parent, role = job["parent"], job["executor"]
        caller = ROOT if parent == r["work_id"] else r["jobs"][parent]["executor"]
        kind = "service" if key in parents else "worker"
        roles[role] = dict(kind=kind, version="1.0.0", loaded="1.0.0")
        grants[key] = dict(id="grant-"+key, caller=caller, scope="draft",
                           **{k: v for k, v in job.items() if k != "needs"})
        shares.extend([dep, key] for dep in job["needs"])
    return dict(request=r, receipts={}, prior=None,
                policy=dict(project_id=r["project_id"], owner=r["owner"], coverage="checked",
                            source_revision=r["source_revision"], roles=roles, grants=grants, shares=shares))


class Example:
    """In-memory stand-in for an existing task. Single writer only."""

    def __init__(self):
        self.s = fixture(batch())
        self.calls = []
        self.pending = None
        self.text = {}

    def peek(self):
        return len(self.calls)

    def read(self, cursor):
        return deepcopy(self.s)

    def claim(self, cursor, packet):
        if self.pending or cursor != self.peek() or pulse(self.s, 1)["ready"] != [packet]:
            return None
        self.pending = deepcopy(packet)
        return cursor

    def execute(self, lease, packet):
        self.calls.append(packet)
        key = packet["work_id"]
        refs = {r["from_work"]: self.text[r["result"]] for r in packet["inputs"]}
        if key == "copy":
            return "Blue bowl. Size unknown."
        if key == "brief":
            return "One photo with this caption. " + refs["copy"]
        if key == "art":
            return "Layout draft. " + refs["brief"]
        if key == "card":
            return refs["copy"]
        if key == "promo":
            return "A single find. " + refs["card"]
        if key == "facebook":
            return "Facebook preview only. " + refs["promo"]
        if key == "placement":
            return refs["facebook"]
        return refs["placement"]

    def verify_and_record(self, lease, observation):
        packet = self.pending
        if (lease != self.peek()-1 or packet != self.calls[-1] or
                packet["scope"] != "draft" or "Blue bowl. Size unknown." not in observation):
            raise ValueError
        key = packet["work_id"]
        self.text[key+"-ref"] = observation
        row = dict(assignment=packet, status="DRAFT", result=key+"-ref", evidence=key+"-proof",
                   effects=[], blockers=[], verified=True, next_action="review")
        self.s["receipts"][key] = row
        self.s["prior"] = dict(operation=packet["operation"], status="checkpoint",
                               reference=key+"-proof", verified=True)
        self.pending = None
        return deepcopy(self.s["receipts"][key])


if __name__ == "__main__":
    host = Example()
    for _ in range(1 + len(host.s["request"]["jobs"])):
        reply = wake(host)
        if reply["status"] != "CHECKPOINT":
            break
    if reply["status"] != "REVIEW":
        raise SystemExit("Unfinished example")
    print(json.dumps(dict(status=reply["status"], draft=host.text["batch-ref"],
                          chain=[[p["caller"], p["executor"]] for p in host.calls],
                          external_actions=0), indent=2))
