"""Check a host-verified service path. A valid shape is never authority."""
import re

ROOT = "dot-project-controller"
FIELDS = set(("root project_id root_work_id parent_work_id work_id caller recipient executor "
              "grant observed_grant scope lineage").split())
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}")
ROLE = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
RESERVED = {"user", "controller", "dotprojectcontroller"}
LEAVES = {"chat2project", "chattoproject", "ctp", "dotworkflowbuilder", "dotgithubrelease",
          "dotgrantradar", "grantradar"}


def authorized(d, caller, executor, work_id):
    """Caller and observed_grant must come from independent trusted host checks."""
    if type(d) is not dict or set(d) != FIELDS:
        return False
    path = d["lineage"]
    if type(path) is not list or len(path) < 2:
        return False
    values = [v for k, v in d.items() if k != "lineage"]
    if not all(type(v) is str and LABEL.fullmatch(v) for v in values + path):
        return False
    if not (d["scope"] == "draft" and d["grant"] == d["observed_grant"]
            and d["root"] == path[0] == ROOT
            and d["caller"] == caller == path[-1] == d["recipient"]
            and d["executor"] == executor and d["work_id"] == work_id
            and len({d["root_work_id"], d["parent_work_id"], work_id}) == 3):
        return False
    roles = path[1:] + [executor]
    if not all(ROLE.fullmatch(x) for x in roles):
        return False
    names = [r.replace("-", "") for r in roles]
    return (len(set(names)) == len(names) and not RESERVED.intersection(names)
            and not LEAVES.intersection(names[:-1])
            and names[-1] not in {"ctp", "chat2project", "dotgrantradar", "grantradar"}
            and (names[-1] != "chattoproject" or executor == "chat-to-project"))
