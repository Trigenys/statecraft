"""RD-11 experiment, not the production simulation kernel."""
import json
import re
import unittest
from copy import deepcopy
from transitions.extensions import HierarchicalMachine

def tree(paths):
    root = {}
    for path in paths:
        cursor = root
        for part in path.split("."):
            if not re.fullmatch(r"[a-z][a-z0-9]*", part):
                raise ValueError("invalid state segment")
            cursor = cursor.setdefault(part, {})
    def emit(nodes):
        return [{"name": key, "children": emit(children)}
                if children else key for key, children in sorted(nodes.items())]
    return emit(root)

def name(path):
    return path.replace(".", "_")

class Region:
    def __init__(self, spec, state, before):
        self.before = before
        self.machine = HierarchicalMachine(
            model=self, states=tree(spec["states"]), initial=name(state),
            auto_transitions=False, ignore_invalid_triggers=True)
        for rule in spec["rules"]:
            guards = rule.get("requires", {})
            def allowed(guards=guards):
                return all(self.before.get(k) == v for k, v in guards.items())
            self.machine.add_transition("applyevent", name(rule["from"]),
                                        name(rule["to"]), conditions=allowed)

class Situation:
    """One deterministic transaction per event; no domain mutations."""
    def __init__(self, pack, snapshot=None):
        self.pack = deepcopy(pack)
        if not self.pack or any(not spec["states"] for spec in self.pack.values()):
            raise ValueError("empty situation")
        for region, spec in self.pack.items():
            states = set(spec["states"])
            if spec["initial"] not in states:
                raise ValueError("bad initial state")
            keys = set()
            for rule in spec["rules"]:
                key = (rule["event"], rule["from"])
                if key in keys or rule["from"] not in states or rule["to"] not in states:
                    raise ValueError("ambiguous or invalid rule")
                keys.add(key)
                for other, state in rule.get("requires", {}).items():
                    if other not in self.pack or state not in self.pack[other]["states"]:
                        raise ValueError("bad cross-region guard")
        self.state = {k: v["initial"] for k, v in sorted(self.pack.items())}
        self.seen = {}
        if snapshot is not None:
            data = json.loads(snapshot)
            if data["pack"] != self.pack or set(data["state"]) != set(self.pack):
                raise ValueError("snapshot pack mismatch")
            if any(v not in self.pack[k]["states"] for k, v in data["state"].items()):
                raise ValueError("invalid snapshot")
            self.state, self.seen = data["state"], data["seen"]

    def snapshot(self):
        return json.dumps({"pack": self.pack, "state": self.state, "seen": self.seen},
                          sort_keys=True, separators=(",", ":"))

    def dispatch(self, event_id, event):
        if not isinstance(event_id, str) or not event_id or not isinstance(event, str) or not event:
            raise ValueError("invalid event")
        if event_id in self.seen:
            if self.seen[event_id] != event:
                raise ValueError("event ID reused with different payload")
            return False
        before = dict(self.state)
        after = dict(before)
        known = False
        for k, spec in sorted(self.pack.items()):
            rules = [r for r in spec["rules"] if r["event"] == event]
            if not rules:
                continue
            known = True
            model = Region(dict(spec, rules=rules), before[k], before)
            model.applyevent()
            after[k] = model.state.replace("_", ".")
        if not known:
            raise ValueError("unknown event")
        self.state = after
        self.seen[event_id] = event
        return after != before

def fixture():
    deep = "crisis.institution.parliament.committee.review.hearing.vote"
    return {
        "government": {"initial": "stable", "states": ["stable", deep, "resolved"],
          "rules": [
            {"event":"shock","from":"stable","to":deep},
            {"event":"vote","from":deep,"to":"resolved",
             "requires":{"economy":"pressure"}},
            {"event":"relapse","from":"resolved","to":deep}]},
        "economy": {"initial":"normal","states":["normal","pressure","recovering"],
          "rules":[{"event":"shock","from":"normal","to":"pressure"},
                   {"event":"vote","from":"pressure","to":"recovering",
                    "requires":{"government":deep}},
                   {"event":"relapse","from":"recovering","to":"pressure"}]}
    }

class Qualification(unittest.TestCase):
    def test_parallel_and_deep(self):
        s = Situation(fixture())
        self.assertTrue(s.dispatch("1", "shock"))
        self.assertEqual(len(s.state["government"].split(".")), 7)
        self.assertEqual(s.state["economy"], "pressure")
    def test_cross_region_same_prestate(self):
        s = Situation(fixture())
        s.dispatch("1","shock")
        s.dispatch("2","vote")
        self.assertEqual(s.state, {"government":"resolved","economy":"recovering"})
    def test_loop(self):
        s = Situation(fixture())
        s.dispatch("1","shock")
        for i in range(2, 22, 2):
            s.dispatch(str(i),"vote")
            s.dispatch(str(i+1),"relapse")
        self.assertEqual(s.state["economy"],"pressure")
    def test_dedup_and_conflict(self):
        s = Situation(fixture())
        s.dispatch("1","shock")
        old = s.snapshot()
        self.assertFalse(s.dispatch("1","shock"))
        with self.assertRaises(ValueError):
            s.dispatch("1","vote")
        self.assertEqual(s.snapshot(),old)
    def test_restore_and_replay(self):
        s = Situation(fixture())
        s.dispatch("1","shock")
        restored = Situation(fixture(),s.snapshot())
        for item in (s,restored):
            item.dispatch("2","vote")
        self.assertEqual(s.snapshot(),restored.snapshot())
    def test_unknown_atomic(self):
        s = Situation(fixture())
        old = s.snapshot()
        with self.assertRaises(ValueError):
            s.dispatch("x","unknown")
        self.assertEqual(old,s.snapshot())
    def test_guard_block(self):
        s = Situation(fixture())
        s.dispatch("1","shock")
        s.state["economy"] = "normal"
        self.assertFalse(s.dispatch("2","vote"))
        self.assertEqual(s.state["economy"],"normal")
    def test_order_independence(self):
        p = fixture()
        a,b = Situation(p),Situation(dict(reversed(list(p.items()))))
        for i,e in enumerate(("shock","vote","relapse")):
            a.dispatch(str(i),e)
            b.dispatch(str(i),e)
        self.assertEqual(a.snapshot(),b.snapshot())
    def test_depth_generated(self):
        paths = ["start", ".".join("s"+str(i) for i in range(32))]
        spec={"initial":"start","states":paths,
              "rules":[{"event":"go","from":"start","to":paths[1]}]}
        s=Situation({"demo":spec})
        s.dispatch("1","go")
        self.assertEqual(s.state["demo"],paths[1])
    def test_invalid_pack(self):
        p=fixture()
        p["government"]["rules"].append(p["government"]["rules"][0])
        with self.assertRaises(ValueError):
            Situation(p)

if __name__ == "__main__":
    unittest.main()
