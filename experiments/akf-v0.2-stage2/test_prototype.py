"""Read-only repeatable tests for the experimental fixtures.
No network, no memory commands, no live mutations. Requires PyYAML.
"""
import copy
import json
import unittest
from unittest.mock import patch
from pathlib import Path
import yaml
import prototype as p
import usage_trial as t
from datetime import datetime, timezone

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

class KnowledgeUsageTrial(unittest.TestCase):
    def setUp(self):
        self.c=t.Catalog(corpus)
    def test_six_equivalent_task_packets(self):
        packets=t.build_packets(self.c)
        scores=t.compare_packets(packets)
        self.assertEqual(len(scores),6)
        self.assertEqual(sum(len(v["legacy"]) for v in scores.values()),43)
        for name,s in scores.items():
            self.assertTrue(all(s["legacy"].values()), (name,s["legacy"]))
            self.assertTrue(all(s["akf"].values()), (name,s["akf"]))
    def test_akf_projection_does_not_reopen_originals(self):
        with patch.object(p,"text",side_effect=AssertionError("Original file reopened")):
            packets=t.build_packets(self.c)
            output=t.packet_markdown("hermes",packets["hermes"])
            self.assertIn("decision:forum:hermes@1",output)
    def test_contract_metadata_conflict_negative_controls(self):
        original=t.build_packets(self.c)["set_aid"]
        self.assertTrue(t.contract_consistency(original))
        bad=copy.deepcopy(original); bad["constraints"]["writes_allowed"]=True
        self.assertFalse(t.contract_consistency(bad))
        bad=copy.deepcopy(original); bad["inputs"][0]["on_missing"]="guess"
        self.assertFalse(t.contract_consistency(bad))
        bad=copy.deepcopy(original)
        bad["requirements"][4]["content"]=bad["requirements"][4]["content"].replace("does not write GitHub","writes GitHub")
        self.assertFalse(t.contract_consistency(bad))
    def test_hermes_linked_context_not_isolated(self):
        packet=t.build_packets(self.c)["hermes"]
        self.assertEqual(packet["id"],"decision:forum:hermes")
        self.assertEqual(packet["status"]["implementation"],"untested")
        self.assertEqual(packet["boundary"]["id"],"spec:forum")
        self.assertEqual(packet["memory_boundary"]["id"],"spec:memory")
        self.assertIn("not an adopted Forum architecture",packet["content"])
        self.assertIn("remain undecided",packet["boundary"]["content"])
        self.assertIn("automated graph engine",packet["memory_boundary"]["content"])
        broken=copy.deepcopy(packet)
        del broken["memory_boundary"]
        self.assertFalse(t.score(t.content_corpus(broken),t.ORACLE["hermes"])["manual memory limit"])
    def test_contract_bundle_and_machine_readable_guards(self):
        packet=t.build_packets(self.c)["set_aid"]
        self.assertEqual({r["id"] for r in packet["requirements"]},{f"req:set-aid:{i:03}" for i in range(1,7)})
        self.assertEqual(packet["inputs"][0]["on_missing"],"ask user")
        self.assertFalse(packet["constraints"]["writes_allowed"])
        self.assertFalse(packet["constraints"]["memory_load_allowed"])
        self.assertEqual(packet["constraints"]["scope"],"current conversation")
        self.assertEqual(packet["governing_relation"]["target"],"contract:context-protocol")
        with self.assertRaisesRegex(t.ResolutionError,"legacy_pointer_only"):
            self.c.follow(packet["governing_relation"])
        # The original governing document is available as a pinned legacy source, not as
        # an executable AKF contract, and is not silently mistaken for one.
        self.assertEqual(packet["sources"][0]["locator"]["blob_sha"],p.sha("specifications/contracts/CONTEXT_PROTOCOL.md"))
        broken=copy.deepcopy(packet); broken["requirements"].pop()
        self.assertFalse(t.score(t.content_corpus(broken),t.ORACLE["set_aid"])["switch confirmation"])
    def test_epistemic_scope_and_evidence_provenance(self):
        packet=t.build_packets(self.c)["evidence"]
        self.assertEqual(packet["status_scope"]["epistemic"],"documentary recovery only")
        self.assertEqual(packet["status"]["epistemic"],"partially_supported")
        self.assertEqual({s["id"] for s in packet["sources"]},{"src:memory:06","src:memory:07","src:memory:08","src:memory:09"})
        plan=packet["sources"][0]
        self.assertIn("not executed",plan["summary"])
        self.assertIn("not independently re-audited",plan["summary_provenance"])
        self.assertIsNone(packet["sources"][1]["summary"])
    def test_local_address_survives_reordering_and_cannot_guess(self):
        before=self.c.local(p.SELECTED,1,"objections","objection-002")
        revised=self.c.resolve(p.SELECTED,1)
        revised["revision"]=2
        revised["objections"]=list(reversed(revised["objections"]))
        self.c.add_revision(revised,select=True)
        self.assertEqual(before,self.c.local(p.SELECTED,"latest","objections","objection-002"))
        self.assertEqual(before,self.c.local(p.SELECTED,1,"objections","objection-002"))
        with self.assertRaisesRegex(t.ResolutionError,"missing_or_ambiguous_block"):
            self.c.local(p.SELECTED,1,"objections","objection-999")
    def test_relocation_vs_path_links(self):
        result=t.relocation_trial(self.c)
        self.assertEqual(len(result["baseline_affected_link_occurrences"]),10)
        self.assertEqual(len(result["baseline_affected_documents"]),4)
        self.assertEqual(result["akf_affected_incoming_relations"],4)
        self.assertEqual(result["akf_relation_edits"],0)
        self.assertEqual(result["akf_placement_edits"],1)
        self.assertTrue(result["akf_units_unchanged"])
        self.assertEqual(result["akf_resolved_after_move"],["spec:forum"]*4)
    def test_wrong_placement_never_returns_wrong_letter(self):
        self.c.placement[("spec:forum",1)]=self.c.placement[("spec:memory",1)]
        with self.assertRaisesRegex(t.ResolutionError,"identity_mismatch"):
            self.c.resolve("spec:forum",1)
        self.c.placement[("spec:forum",1)]="trial://missing"
        with self.assertRaisesRegex(t.ResolutionError,"missing_placement"):
            self.c.resolve("spec:forum",1)
    def test_pinned_vs_current_real_fixture_synthetic_revision(self):
        uid="decision:forum:hermes"
        old=self.c.resolve(uid,1)
        new=copy.deepcopy(old); new["revision"]=2; new["content"]+="\n[TRIAL REVISION ONLY]"
        self.c.add_revision(new,select=True)
        self.assertEqual(self.c.resolve(uid,"latest"),new)
        self.assertEqual(self.c.resolve(uid,1),old)
        parent=self.c.resolve("spec:forum",1)
        relation=next(r for r in parent["relations"] if r["target"]==uid)
        self.assertEqual(self.c.follow(relation),old)
        # The aggregate's pinned historical projection must not silently change.
        self.assertEqual(p.render_spec(parent,self.c.units),p.text(p.FOR))
        # A new aggregate must explicitly choose a new child revision.
        parent2=copy.deepcopy(parent); parent2["revision"]=2
        parent2["document"]["section_units"]["Initial engineering direction"]["revision"]=2
        next(r for r in parent2["relations"] if r["target"]==uid)["revision"]=2
        self.c.add_revision(parent2,select=True)
        self.assertIn("[TRIAL REVISION ONLY]",p.render_spec(parent2,self.c.units))
        self.assertEqual(p.render_spec(parent,self.c.units),p.text(p.FOR))
        with self.assertRaisesRegex(t.ResolutionError,"immutable_revision"):
            self.c.add_revision(new,select=True)
        with self.assertRaisesRegex(t.ResolutionError,"missing_pinned_revision"):
            self.c.resolve(uid,999)
        del self.c.current[uid]
        with self.assertRaisesRegex(t.ResolutionError,"ambiguous_latest"):
            self.c.resolve(uid,"latest")
    def test_single_authoritative_edit_generates_both_views(self):
        result=t.edit_trial(self.c)
        self.assertEqual(result["legacy_occurrences_before"],[1,1])
        self.assertEqual(result["legacy_one_edit_visible"],[True,False])
        self.assertEqual(result["akf_payload_edits"],1)
        self.assertEqual(result["akf_regenerated_views_contain_edit"],[True,True])
        self.assertTrue(result["old_revision_unchanged"])
        self.assertTrue(result["old_projection_unchanged"])
    def test_publication_expiry_scope_and_no_renewal(self):
        pubs=t.publication_samples()
        original=copy.deepcopy(pubs)
        u=self.c.resolve(p.SELECTED,1)
        start=datetime(2026,12,18,9,tzinfo=timezone.utc)
        boundary=datetime(2026,12,19,9,tzinfo=timezone.utc)
        both={"trial:scope:a","trial:scope:b"}
        self.assertEqual(len(t.publication_view(self.c,pubs,start,both)),2)
        self.assertEqual(len(t.publication_view(self.c,pubs,start,{"trial:scope:a"})),1)
        self.assertEqual(t.publication_view(self.c,pubs,start,set()),[])
        remaining=t.publication_view(self.c,pubs,boundary,both)
        self.assertEqual([r["publication"]["id"] for r in remaining],["trial:pub:two"])
        self.assertEqual(remaining[0]["knowledge"],u)
        self.assertEqual(pubs,original)
        self.assertEqual(self.c.resolve(p.SELECTED,1),u)
    def test_legacy_unknown_revision_no_silent_repair(self):
        u=self.c.resolve(p.SELECTED,1)
        for r in u["relations"]:
            self.assertIsNone(r["revision"])
            with self.assertRaisesRegex(t.ResolutionError,"unknown_revision"):
                self.c.follow(r)
        self.assertEqual(u["sources"][2]["locator"]["path"],"context/CONTEXT_PROTOCOL.md")
        self.assertIsNone(u["sources"][2]["locator"]["snapshot_observation"])
    def test_generated_projections_addressable_and_source_linked(self):
        packets=t.build_packets(self.c)
        for k,pkt in packets.items():
            result=t.packet_markdown(k,pkt)
            self.assertIn(pkt["id"]+"@"+str(pkt["revision"]),result)
            self.assertIn(pkt["origin"]["uri"],result)
            for label,found in t.score(result,t.ORACLE[k]).items():
                self.assertTrue(found,(k,label))
        result=t.packet_markdown("objections",packets["objections"])
        self.assertIn("objection-002",result)
        self.assertIn("Original source path unresolved",result)

if __name__=="__main__":
    unittest.main(verbosity=2)
