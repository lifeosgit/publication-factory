"""One event-driven Controller check. No database, scheduler, model or network."""
from collections import defaultdict
from graphlib import TopologicalSorter
from hashlib import sha256
import json
import re

ROOT = "dot-project-controller"
LABEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,95}")
ROLE = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
LEAVES = {"chattoproject", "dotworkflowbuilder", "dotgithubrelease", "dotgrantradar", "grantradar"}
RESERVED = {"controller", "dotprojectcontroller", "user", "ctp", "chat2project"}


def require(value):
    if not value:
        raise ValueError("unverified route")


def labels(*values):
    require(all(type(v) is str and LABEL.fullmatch(v) for v in values))


def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()))


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def plan(request, policy):
    """Check the service plan against separate trusted grants. No recursive calls."""
    fields(request, "project_id work_id event_id run_id source_revision owner trigger jobs")
    fields(policy, "project_id owner source_revision coverage roles grants shares")
    for k in ("project_id", "owner", "source_revision"):
        require(request[k] == policy[k])
    require(policy["coverage"] == "checked")
    require(request["trigger"] in ("event", "hook", "manual", "schedule"))
    labels(*(v for k, v in request.items() if k != "jobs"))
    root, jobs = request["work_id"], request["jobs"]
    require(type(jobs) is dict and 0 < len(jobs) <= 4096 and root not in jobs)
    roles, grants = policy["roles"], policy["grants"]
    require(type(grants) is dict and set(grants) == set(jobs))
    require(type(roles) is dict and type(policy["shares"]) is list)
    require(set(roles) == {j["executor"] for j in jobs.values()})
    require(len(policy["shares"]) <= 8192)
    shares = set()
    for pair in policy["shares"]:
        require(type(pair) is list and len(pair) == 2)
        source, target = pair
        require(source in jobs and target in jobs and source != target)
        require((source, target) not in shares)
        shares.add((source, target))
    children = defaultdict(list)
    needs, outputs = {}, set()
    for key, job in jobs.items():
        fields(job, "parent executor output test source needs")
        parent, role = job["parent"], job["executor"]
        labels(key, role, parent, job["source"], job["output"], job["test"])
        require(ROLE.fullmatch(role) and role.replace("-", "") not in RESERVED)
        require(parent == root or parent in jobs)
        caller = ROOT if parent == root else jobs[parent]["executor"]
        if parent != root:
            require(roles[caller]["kind"] == "service")
            require(caller.replace("-", "") not in LEAVES)
            require(role.replace("-", "") not in {"dotgrantradar", "grantradar"})
        spec = roles[role]
        fields(spec, "kind version loaded")
        require(spec["kind"] in ("service", "worker"))
        name = role.replace("-", "")
        if name in LEAVES:
            require(spec["kind"] == "worker" and role in {
                "chat-to-project", "dot-github-release", "dot-workflow-builder",
                "grant-radar", "dot-grant-radar"})
        labels(spec["version"])
        if role in ("chat-to-project", "dot-workflow-builder", "dot-github-release"):
            required = "1.1.1" if role == "dot-github-release" else "2.8.0"
            require(spec["version"] == required)
        grant = grants[key]
        fields(grant, "id caller executor parent source output test scope")
        labels(grant["id"])
        require(grant["scope"] == "draft" and grant["caller"] == caller)
        require(all(grant[k] == job[k] for k in ("executor", "parent", "source", "output", "test")))
        require(job["output"] not in outputs)
        outputs.add(job["output"])
        children[parent].append(key)
        peers = job["needs"]
        require(type(peers) is list and len(peers) <= 16 and len(peers) == len(set(peers)))
        for peer in peers:
            require((peer, key) in shares)
        needs[key] = set(peers)
    require(len({g["id"] for g in grants.values()}) == len(jobs))
    # Check reachability and ancestor aliases without copying the whole path into every job.
    stack, active, visited = [(root, False)], set(), 0
    while stack:
        key, exiting = stack.pop()
        name = ROOT if key == root else jobs[key]["executor"].replace("-", "")
        if exiting:
            active.remove(name)
            continue
        require(name not in active)
        require(len(children[key]) <= 16)
        active.add(name)
        visited += 1
        stack.append((key, True))
        stack.extend((child, False) for child in children[key])
        if key != root:
            require(not needs[key].intersection(children[key]))
            needs[key].update(children[key])
    require(visited == len(jobs) + 1)
    return list(TopologicalSorter(needs).static_order()), children


def binding(request, policy):
    """Stable across event sources and retries. Availability can recover."""
    core = {k: v for k, v in request.items() if k not in ("event_id", "run_id", "trigger")}
    routes = {k: {a: v[a] for a in ("kind", "version")} for k, v in policy["roles"].items()}
    return digest([core, routes, policy["grants"], sorted(policy["shares"])])


def envelope(r, policy, key, refs, signature):
    job = r["jobs"][key]
    parent, role = job["parent"], job["executor"]
    caller = ROOT if parent == r["work_id"] else r["jobs"][parent]["executor"]
    packet = {k: r[k] for k in ("project_id", "event_id", "run_id", "source_revision", "owner")}
    packet.update(work_id=key, root_work_id=r["work_id"], parent_work_id=parent,
                  caller=caller, recipient=caller, executor=role, version=policy["roles"][role]["version"],
                  scope="draft", expected_output=job["output"], acceptance_test=job["test"],
                  source=job["source"], inputs=refs, grant=policy["grants"][key]["id"], operation=signature)
    return packet


def delegation(packet, request, observed_grant):
    """Resolve the path only for an active managed call. Host independently checks grant."""
    job = request["jobs"][packet["work_id"]]
    require(all(packet[k] == request[k] for k in ("project_id", "source_revision", "owner",
                                                  "event_id", "run_id")))
    require(packet["root_work_id"] == request["work_id"] and packet["scope"] == "draft")
    require(packet["executor"] == job["executor"] and packet["source"] == job["source"])
    require(packet["expected_output"] == job["output"] and packet["acceptance_test"] == job["test"])
    require(packet["parent_work_id"] == job["parent"] and packet["grant"] == observed_grant)
    path = []
    key = packet["parent_work_id"]
    while key != request["work_id"]:
        require(len(path) < len(request["jobs"]))
        job = request["jobs"][key]
        path.append(job["executor"])
        key = job["parent"]
    require(path and path[0] == packet["caller"] == packet["recipient"])
    result = {k: packet[k] for k in ("project_id", "work_id", "parent_work_id", "root_work_id",
                                     "caller", "executor", "recipient", "scope", "grant")}
    return dict(result, root=ROOT, lineage=[ROOT, *reversed(path)], observed_grant=observed_grant)


def checked(packet, receipt):
    """The host attests to the actual call, original run and independent acceptance."""
    fields(receipt, "assignment status result evidence effects blockers next_action verified")
    original = receipt["assignment"]
    labels(original["run_id"], original["event_id"], receipt["result"], receipt["evidence"],
           receipt["next_action"])
    require(original == dict(packet, run_id=original["run_id"], event_id=original["event_id"]))
    require(receipt["status"] == "DRAFT" and receipt["verified"] is True)
    require(receipt["effects"] == [] and receipt["blockers"] == [])
    return dict(from_work=packet["work_id"], producer=packet["executor"],
                event_id=original["event_id"], run_id=original["run_id"],
                revision=packet["source_revision"], result=receipt["result"],
                evidence=receipt["evidence"])


def pulse(snapshot=None, limit=8):
    """Return a bounded ready set. A proposal is never a reservation or a receipt."""
    if snapshot is None:
        return {"status": "IDLE", "ready": []}
    try:
        fields(snapshot, "request policy prior receipts")
        r, policy = snapshot["request"], snapshot["policy"]
        require(type(limit) is int and 1 <= limit <= 64)
        order, children = plan(r, policy)
        signature = binding(r, policy)
        prior, rows = snapshot["prior"], snapshot["receipts"]
        require(type(rows) is dict and set(rows) <= set(order))
        if prior is not None:
            fields(prior, "operation status reference verified")
            require(prior["operation"] == signature and prior["verified"] is True)
            labels(prior["reference"])
            if prior["status"] == "accepted":
                require(not rows)
                return dict(status="SKIP", ready=[], result=prior["reference"])
            require(prior["status"] == "checkpoint")
        else:
            require(not rows)
        ready, held, done = [], {}, {}
        # Do not manufacture missing history beneath a prior attempt. Keep unrelated
        # sibling branches eligible even when one service has lost a checkpoint.
        required, unavailable = set(rows), set()
        for key in reversed(order):
            job = r["jobs"][key]
            role = policy["roles"][job["executor"]]
            if job["parent"] in unavailable or role["loaded"] != role["version"]:
                unavailable.add(key)
            if key in required:
                required.update(children[key])
                required.update(job["needs"])
        for key in order:
            job = r["jobs"][key]
            inputs = sorted(children[key]) + job["needs"]
            if not all(k in done for k in inputs):
                # Do not recreate missing inputs to justify an old effect.
                if key in rows:
                    held[key] = "reconcile-dependency"
                continue
            packet = envelope(r, policy, key, [done[k] for k in inputs], signature)
            if key in rows:
                try:
                    done[key] = checked(packet, rows[key])
                except (TypeError, ValueError, KeyError):
                    held[key] = "reconcile"
                continue
            if key in required:
                held[key] = "reconcile-dependency"
            elif key in unavailable:
                held[key] = "unavailable"
            elif len(ready) < limit:
                ready.append(packet)
        if len(done) == len(order):
            return dict(status="REVIEW", ready=[], operation=signature,
                        results=[done[k] for k in sorted(children[r["work_id"]])])
        return dict(status="READY" if ready else "HOLD", operation=signature, ready=ready, held=held)
    except (ValueError, KeyError, TypeError, RecursionError):
        return {"status": "HOLD", "ready": [], "reason": "reconcile"}


def wake(host):
    """At most one draft call. Any uncertainty leaves the host claim in place."""
    try:
        cursor = host.peek()
        if cursor is None:
            return pulse()
        snapshot = host.read(cursor)
        require(snapshot is not None)
        decision = pulse(snapshot, limit=1)
        if decision["status"] != "READY":
            return decision
        packet = decision["ready"][0]
        expected = digest(packet)
        lease = host.claim(cursor, packet)
        if lease is None:
            return {"status": "HOLD", "reason": "recheck-claim", "ready": []}
        require(digest(packet) == expected)
        observation = host.execute(lease, packet)
        require(digest(packet) == expected)
        row = host.verify_and_record(lease, observation)
        require(digest(packet) == expected and row["assignment"] == packet)
        proof = checked(packet, row)
        return {"status": "CHECKPOINT", "receipt": proof, "ready": []}
    except Exception:
        return {"status": "HOLD", "reason": "reconcile", "ready": []}
