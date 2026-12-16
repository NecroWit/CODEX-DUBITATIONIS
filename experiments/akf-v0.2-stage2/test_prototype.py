"""Read-only repeatable tests for the experimental fixtures.
No network, no memory commands, no live mutations. Requires PyYAML.
"""
import copy
import json
import unittest
from pathlib import Path
import yaml
import prototype as p

HERE=Path(__file__).resolve().parent
corpus=yaml.safe_load((HERE/"fixtures.yaml").read_text())
units={(x["id"],x["revision"]):x for x in corpus["units"]}
old_file=yaml.safe_load(p.text(p.PRIME))
old=next(x for x in old_file["records"] if x["id"]==p.SELECTED)
baseline_paths=[p.MEM,p.MEM.replace(".md",".txt"),p.FOR,p.FOR.replace(".md",".txt"),p.SET]
def resolve(target, revision, index, pointers):
    if revision is None:
        return "unknown_revision"
    if revision=="latest":
        matches=[k for k in index if k[0]==target]
        if len(matches)>1: return "ambiguous_latest"
        if len(matches)==1:return "resolved_akf"
        if target in pointers:return "legacy_pointer_only"
        return "missing"
    return "resolved_akf" if (target,revision) in index else "missing_pinned_revision"

class AKFTrial(unittest.TestCase):
    def test_deterministic_conversion(self):
        self.assertEqual(p.build()[0],corpus)
    def test_basic_envelope(self):
        self.assertEqual(len(units),len(corpus["units"]))
        self.assertEqual(len(units),7)
        for o in units.values():
            self.assertEqual(o["schema_version"],"0.2")
            self.assertIsInstance(o["revision"],int)
            self.assertIsInstance(o["content"],str)
            self.assertIsInstance(o["status"],dict)
            self.assertEqual(o["provenance"]["origin"]["revision"],p.BASELINE)
            self.assertTrue(o["summary"])
    def test_memory_roundtrip(self):
        self.assertEqual(p.render_spec(units[("spec:memory",1)],units),p.text(p.MEM))
        self.assertEqual(units[("spec:memory",1)]["status_scope"]["epistemic"],"documentary recovery only")
    def test_forum_roundtrip(self):
        self.assertEqual(p.render_spec(units[("spec:forum",1)],units),p.text(p.FOR))
        self.assertEqual(units[("principle:forum:cooperation",1)]["status"]["lifecycle"],"proposed")
        self.assertEqual(units[("decision:forum:hermes",1)]["status"]["implementation"],"untested")
        self.assertEqual(units[("question:forum:handoff",1)]["status"]["epistemic"],"unresolved")
    def test_companion_annotations(self):
        for id,path in [("spec:memory",p.MEM),("spec:forum",p.FOR)]:
            o=units[(id,1)]
            annotations,notes=p.source_annotations(path)
            self.assertEqual({s["label"]:s["summary"] for s in o["sources"]},annotations)
            self.assertEqual(o["document"]["notes"],notes)
            human=p.render_human(o,units)
            self.assertIn(o["summary"],human)
            self.assertIn(notes,human)
            for s in o["sources"]:
                self.assertIn(s["locator"]["uri"],human)
                if s["summary"]: self.assertIn(s["summary"],human)
    def test_set_aid_roundtrip_and_safety(self):
        o=units[("contract:set-aid",1)]
        self.assertEqual(p.render_contract(o),p.text(p.SET))
        self.assertEqual(len(o["requirements"]),6)
        self.assertEqual(len({r["id"] for r in o["requirements"]}),6)
        self.assertEqual(o["inputs"],[{"name":"aid","type":"uuidv7","required":True,"on_missing":"ask user"}])
        self.assertEqual(o["constraints"],{"writes_allowed":False,"memory_load_allowed":False,"scope":"current conversation"})
        # Independent checkpoints, not an implementation: text preserves all these obligations.
        full=p.render_contract(o)
        for rule in ["if absent, ask for it","exactly one","If missing or duplicated","Do not create an entry",
            "Fetch **only**","agent_id","On mismatch, stop","Report the selected AID, agent ID, display name and file path",
            "after context loss","does not load the individual records","does not write GitHub, change modus, rename a chat",
            "explicit confirmation before switching","Never combine or overwrite","persistent client-side session setting"]:
            self.assertIn(rule,full)
    def test_personal_record_roundtrip(self):
        o=units[(p.SELECTED,1)]
        self.assertEqual(p.render_record(o),old)
        self.assertEqual(len(o["objections"]),4)
        self.assertEqual(len({a["id"] for a in o["objections"]}),4)
        self.assertEqual(len(o["sources"]),5)
        for k in ["schema_version","scope","agent_id","aid","display_name","modus","model"]:
            self.assertEqual(o["legacy_v03"][k],old_file[k])
        self.assertEqual(o["legacy_v03"]["file_updated_at"],old_file["updated_at"])
        self.assertNotIn("created_at",o) # record creation instant unknown
    def test_reference_audit(self):
        counts={}
        for o in units.values():
            for r in o["relations"]:
                outcome=resolve(r["target"],r["revision"],units,corpus["legacy_pointer_registry"])
                counts[outcome]=counts.get(outcome,0)+1
        self.assertEqual(counts,{"resolved_akf":8,"legacy_pointer_only":8,"unknown_revision":2})
        # The original context path has been moved. Do not repair silently.
        o=units[(p.SELECTED,1)]
        stale=o["sources"][2]["locator"]
        self.assertEqual(stale["path"],"context/CONTEXT_PROTOCOL.md")
        self.assertIsNone(stale["snapshot_observation"])
        self.assertNotIn(stale["path"],p.DATA["tree"])
        self.assertIn("specifications/contracts/CONTEXT_PROTOCOL.md",p.DATA["tree"])
        for o in units.values():
            for s in o["sources"]:
                loc=s["locator"]
                if "blob_sha" in loc:
                    self.assertEqual(loc["blob_sha"],p.DATA["tree"][loc["path"]])
    def test_reference_fail_closed(self):
        self.assertEqual(resolve("spec:forum",1,units,{}),"resolved_akf")
        self.assertEqual(resolve("spec:forum",2,units,{}),"missing_pinned_revision")
        self.assertEqual(resolve("missing", "latest",units,{}),"missing")
        self.assertEqual(resolve("spec:forum",None,units,{}),"unknown_revision")
        two=dict(units); two[("spec:forum",2)]=copy.deepcopy(units[("spec:forum",1)])
        self.assertEqual(resolve("spec:forum","latest",two,{}),"ambiguous_latest")
        self.assertEqual(resolve("spec:forum",1,two,{}),"resolved_akf")
    def test_loss_detection_controls(self):
        o=copy.deepcopy(units[("contract:set-aid",1)])
        o["requirements"][-1]["content"]=""
        self.assertNotEqual(p.render_contract(o),p.text(p.SET))
        o=copy.deepcopy(units[(p.SELECTED,1)])
        o["objections"].pop()
        self.assertNotEqual(p.render_record(o),old)
        o=copy.deepcopy(units[("spec:memory",1)])
        o["content"]=o["content"].replace("expiry does not delete","expiry deletes")
        self.assertNotEqual(p.render_spec(o,units),p.text(p.MEM))
        o=copy.deepcopy(units[("principle:forum:cooperation",1)])
        o["content"]=o["content"].replace("not an adopted amendment","an adopted amendment")
        bad=dict(units); bad[(o["id"],1)]=o
        self.assertNotEqual(p.render_spec(units[("spec:forum",1)],bad),p.text(p.FOR))

if __name__=="__main__":
    unittest.main(verbosity=2)
