"""Operational AKF trial using the frozen fixture. Not Hermes or a production resolver.
Only the comparison adapter reads original files; the AKF adapter uses fixture units.
Query routes are explicit, not inferred from natural language.
"""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import json
import posixpath
import re
import yaml
import prototype as p

HERE=Path(__file__).resolve().parent
CORPUS=yaml.safe_load((HERE/"fixtures.yaml").read_text())
UNITS={(u["id"],u["revision"]):u for u in CORPUS["units"]}
OLD=yaml.safe_load(p.text(p.PRIME))
RECORD=next(r for r in OLD["records"] if r["id"]==p.SELECTED)

class ResolutionError(Exception):
    pass

class Catalog:
    """In-memory trial index: identity and revision are separate from placement."""
    def __init__(self, corpus):
        self.placement={}
        self.storage={}
        self.current={}
        self.legacy=deepcopy(corpus["legacy_pointer_registry"])
        for u in corpus["units"]:
            self.add_revision(u, select=False)
        for uid in {k[0] for k in self.placement}:
            revisions=[k[1] for k in self.placement if k[0]==uid]
            if len(revisions)==1:
                self.current[uid]=revisions[0]
    @property
    def units(self):
        return {k:self.resolve(*k) for k in self.placement}
    def add_revision(self, unit, select=False):
        k=(unit["id"],unit["revision"])
        if k in self.placement: raise ResolutionError("immutable_revision")
        self.placement[k]="trial://units/"+k[0]+"/"+str(k[1])
        self.storage[self.placement[k]]=deepcopy(unit)
        if select: self.current[k[0]]=k[1]
    def resolve(self, uid, selector):
        if selector is None: raise ResolutionError("unknown_revision")
        if selector=="latest":
            if uid in self.current: selector=self.current[uid]
            elif uid in self.legacy: raise ResolutionError("legacy_pointer_only")
            elif any(k[0]==uid for k in self.placement): raise ResolutionError("ambiguous_latest")
            else: raise ResolutionError("missing")
        k=(uid,selector)
        if k not in self.placement:
            raise ResolutionError("missing_pinned_revision")
        loc=self.placement[k]
        if loc not in self.storage: raise ResolutionError("missing_placement")
        u=self.storage[loc]
        if (u["id"],u["revision"])!=k: raise ResolutionError("identity_mismatch")
        return deepcopy(u)
    def follow(self, relation):
        return self.resolve(relation["target"],relation["revision"])
    def move(self, uid, revision, destination):
        unit=self.resolve(uid,revision)
        if destination in self.storage: raise ResolutionError("destination_exists")
        k=(uid,revision)
        old=self.placement[k]
        self.storage[destination]=self.storage.pop(old)
        self.placement[k]=destination
        return old
    def local(self, uid, revision, field, block_id):
        u=self.resolve(uid,revision)
        matches=[b for b in u.get(field,[]) if b["id"]==block_id]
        if len(matches)!=1: raise ResolutionError("missing_or_ambiguous_block")
        return deepcopy(matches[0])

def source_detail(s):
    loc=s["locator"]
    return {"id":s["id"],"label":s.get("label",loc.get("path",loc.get("uri"))),
            "locator":deepcopy(loc),"summary":s.get("summary"),
            "summary_provenance":s.get("summary_provenance"),
            **({"evidence_status":s["evidence_status"]} if "evidence_status" in s else {})}

def packet(u, content, sources=None, **extra):
    return {"id":u["id"],"revision":u["revision"],"type":u["type"],
            "title":u["title"],"status":deepcopy(u["status"]),
            "content":content,"origin":deepcopy(u["provenance"]["origin"]),
            "sources":[source_detail(s) for s in (u["sources"] if sources is None else sources)],
            **extra}

def select_sources(u,*ids):
    selected=[s for s in u["sources"] if s["id"] in ids]
    if {s["id"] for s in selected}!=set(ids): raise ResolutionError("missing_source")
    return selected

def section(u, title):
    # AKF 0.2 does not assign local IDs to arbitrary Markdown headings.
    # This selection is intentionally explicit and retains that limitation.
    _,parts=p.sections(u["content"])
    if title not in parts: raise ResolutionError("missing_heading")
    return parts[title]

def build_packets(c):
    """Six operational scenarios. Manually mapped routes, not a trained retrieval system."""
    result={}
    # Route using typed part_of and related_to edges, not guessing paths from labels.
    h=c.resolve("decision:forum:hermes","latest")
    parent=c.follow(next(r for r in h["relations"] if r["type"]=="part_of"))
    mem=c.follow(next(r for r in parent["relations"] if r["target"]=="spec:memory"))
    result["hermes"]=packet(h,h["content"],boundary=packet(parent,section(parent,"Status and design boundary"),
                  sources=[],), memory_boundary=packet(mem,section(mem,"Implementation boundary"),
                  select_sources(mem,"src:memory:01","src:memory:02"),status_scope=mem["status_scope"]))
    # All obligations are required to act on a contract. An isolated requirement is for reading,
    # not authorization to execute only a subset.
    a=c.resolve("contract:set-aid","latest")
    result["set_aid"]=packet(a,a["content"],requirements=[c.local(a["id"],a["revision"],"requirements",r["id"]) for r in sorted(a["requirements"],key=lambda r:r["order"])],
                   authority=a["document"]["authority_label"],inputs=a["inputs"],constraints=a["constraints"],
                   governing_relation=a["relations"][0])
    m=c.resolve("spec:memory","latest")
    result["evidence"]=packet(m,section(m,"Evaluation")+"\n\n"+section(m,"Current evidence"),
                   select_sources(m,"src:memory:06","src:memory:07","src:memory:08","src:memory:09"),
                   status_scope=m["status_scope"])
    result["sleep"]=packet(m,section(m,"Sleep and consolidation")+"\n\n"+section(m,"Operational safeguards"),
                   select_sources(m,"src:memory:02","src:memory:05","src:memory:10"),
                   status_scope=m["status_scope"])
    f=c.resolve("principle:forum:cooperation","latest")
    q=c.resolve("question:forum:handoff","latest")
    result["forum"]=packet(f,f["content"],research=packet(q,q["content"]))
    r=c.resolve(p.SELECTED,"latest")
    # Return justification and all objections, not an isolated quote that might change its meaning.
    result["objections"]=packet(r,r["summary"],rationale=[c.local(r["id"],r["revision"],"rationale",x["id"]) for x in r["rationale"]],
                   objections=[c.local(r["id"],r["revision"],"objections",x["id"]) for x in r["objections"]],
                   related=r["relations"],owner=r["contributors"],next_action=r["legacy_v03"]["next_action"])
    return result

def baseline_packets():
    """Fair baseline: direct section selection from MD, XML-free YAML record access,
    and inherited TXT annotations. No forced full-file context for baseline."""
    _,m=p.sections(p.text(p.MEM))
    _,f=p.sections(p.text(p.FOR))
    return {"hermes":f["Initial engineering direction"]+"\n"+f["Status and design boundary"]+"\n"+m["Implementation boundary"],
            "set_aid":p.text(p.SET),
            "evidence":m["Evaluation"]+"\n"+m["Current evidence"],
            "sleep":m["Sleep and consolidation"]+"\n"+m["Operational safeguards"],
            "forum":f["Cultural foundation"]+"\n"+f["Research opportunities"],
            "objections":p.dump(RECORD)}

# Expected content derived from the original requirements and epistemic boundaries,
# not from whether the generated output happens to contain a keyword. Exact source
# phrasing is a conservative method in this no-rephrasing trial.
ORACLE={
 "hermes":[("candidate", "Qwen3-4B-Instruct-2507 in Q4_K_M"),
           ("untested", "remain to be tested before integration"),
           ("not adopted", "not an adopted Forum architecture"),
           ("architecture undecided", "participant selection, agreement rules and implementation remain undecided"),
           ("historical separation", "historical material, not automatically the implementation"),
           ("manual memory limit", "does not establish an automated graph engine")],
 "set_aid":[("missing input","if absent, ask for it"),("do not infer title","Do **not** assume"),
            ("unique lookup","**exactly one**"),("missing or duplicate","If missing or duplicated"),
            ("no alternate AID","Do not create an entry, issue another AID, or select by matching name"),
            ("scope of retrieval","Fetch **only** the registered individual file"),
            ("mismatch stop","On mismatch, stop and report it"),
            ("selection report","Report the selected AID, agent ID, display name and file path"),
            ("context loss","after context loss the user must supply AID again"),
            ("no load","**does not load the individual records**"),
            ("no side effects","does not write GitHub, change modus, rename a chat"),
            ("switch confirmation","explicit confirmation before switching"),
            ("no merge","Never combine or overwrite the two individual memories")],
 "evidence":[("reported with limits","reported as completed with limits"),("persisted artifacts","matching registry AID and issuance event"),
             ("reported recovery","Mnemon reports fresh-chat recovery"),("unaudited","were not independently audited here"),
             ("test plan conflict","still says prepared, not executed"),("no blanket validation","not full protocol or reasoning validation")],
 "sleep":[("author selection","author-selected publication"),("no renewal","no renewal on reading"),
          ("hypothesis distinction","broader hypothesis of offline memory consolidation"),
          ("no implementation","No background sleep implementation is authorized"),
          ("explicit sharing","modus publication requires share_to_modus: true"),
          ("TTL","Default modus TTL is three days"),("no deletion","expiry does not delete personal records"),
          ("non-atomic","Multi-file writes are not atomic; report partial success")],
 "forum":[("not consensus","Cooperation does not require unanimity"),("candidate only","not an adopted amendment to the Codex"),
          ("legitimate criticism","Criticism of arguments, methods and shared goals remains legitimate"),
          ("research handoff","without the full transcript"),("not plan","not an agreed implementation plan")],
 "objections":[("claim vs fact","evidence of a claim, not evidence of an implemented continuity mechanism"),
               ("behavioral alternatives","stylistic agreement alone cannot establish shared lineage"),
               ("addressability not replication","not automatic behavioral reproduction"),
               ("unrun experiment","IDENTITY-01 is a proposal, not a completed experiment"),
               ("next step conditional","If approved, formalize IDENTITY-01")]
}

def content_corpus(value):
    # Include only semantic payload; do not give credit for a source title, summary,
    # raw path or metadata mentioning an obligation the packet omitted.
    chunks=[value["content"]]
    for field in ("requirements","rationale","objections"):
        chunks.extend(x["content"] for x in value.get(field,[]))
    if value.get("next_action"):chunks.append(value["next_action"])
    for field in ("boundary","memory_boundary","research"):
        if field in value:chunks.append(content_corpus(value[field]))
    return "\n".join(chunks)

def score(text, items):
    norm=lambda s:" ".join(s.split())
    return {k:norm(sub) in norm(text) for k,sub in items}

def compare_packets(akf):
    baseline=baseline_packets()
    return {name:{"legacy":score(baseline[name],check),"akf":score(content_corpus(akf[name]),check)}
             for name,check in ORACLE.items()}

def markdown_edges(doc, payload):
    """Observed links in the five frozen baseline documents.
    Relative Markdown targets and absolute repository URLs only.
    One result per occurrence, so duplicate authored links are counted."""
    edges=[]
    for label,href in p.links(payload):
        if not href.startswith("http"):
            edges.append((doc,href,p.resolve_path(doc,href),"relative"))
    for hit in re.finditer(r"https://github\.com/NecroWit/CODEX-DUBITATIONIS/(?:blob|tree)/main/([^\s)]+)",payload):
        target=hit.group(1).rstrip(".,")
        edges.append((doc,hit.group(0).rstrip(".,"),target,"absolute"))
    return edges

def relocation_trial(c):
    # Relocate the Forum MD only. Historical Git pins are excluded by design.
    docs=[p.MEM,p.MEM.replace(".md",".txt"),p.FOR,p.FOR.replace(".md",".txt"),p.SET]
    old,new=p.FOR,"specifications/collaboration/FORUM.md"
    edges=[e for d in docs for e in markdown_edges(d,p.text(d))]
    affected=[]
    for origin,href,target,kind in edges:
        origin2=new if origin==old else origin
        target2=new if target==old else target
        resolved2=p.resolve_path(origin2,href) if kind=="relative" else target
        if resolved2!=target2:
            affected.append({"document":origin,"original_target":target,"href":href,"needed_target":target2})
    rels=[(u["id"],deepcopy(r)) for u in c.units.values() for r in u["relations"]]
    before=deepcopy(c.units)
    forumkey=("spec:forum",1)
    oldloc=c.move(*forumkey,"trial://relocated/forum/unit")
    # Decoy occupying the old placement cannot be selected through stable IDs.
    c.storage[oldloc]=c.resolve("spec:memory",1)
    # Do not mutate historical provenance, original links, or AKF relations.
    after=[(u["id"],deepcopy(r)) for u in c.units.values() for r in u["relations"]]
    forum_references=[(id,r) for id,r in rels if r["target"]=="spec:forum"]
    resolved=[c.follow(r)["id"] for _,r in forum_references]
    return {"baseline_affected_link_occurrences":affected,
            "baseline_affected_documents":sorted({e["document"] for e in affected}),
            "akf_affected_incoming_relations":len(forum_references),
            "akf_relation_edits":sum(a!=b for a,b in zip(rels,after)),
            "akf_placement_edits":1,"akf_units_unchanged":before==c.units,
            "akf_resolved_after_move":resolved}

def edit_trial(c):
    """One synthetic source change; legacy two-copy drift and regenerated views."""
    marker="[TRIAL EDIT ONLY]"
    before="Preserve a Markdown interface."
    legacy=[p.text(p.MEM),p.text(p.MEM.replace(".md",".txt"))]
    legacy_counts=[x.count(before) for x in legacy]
    legacy_after=[legacy[0].replace(before,before+" "+marker),legacy[1]]
    original=c.resolve("spec:memory",1)
    revised=deepcopy(original)
    revised["revision"]=2
    revised["content"]=original["content"].replace(before,before+" "+marker)
    revised["status"]["lifecycle"]="trial_only"
    c.add_revision(revised,select=True)
    index=c.units
    latest=c.resolve("spec:memory","latest")
    pinned=c.resolve("spec:memory",1)
    projections=[p.render_spec(latest,index),p.render_human(latest,index)]
    old_projection=p.render_spec(pinned,index)
    return {"legacy_occurrences_before":legacy_counts,"legacy_one_edit_visible":[marker in x for x in legacy_after],
            "akf_payload_edits":1,"akf_regenerated_views_contain_edit":[marker in x for x in projections],
            "old_revision_unchanged":pinned==original,"old_projection_unchanged":old_projection==p.text(p.MEM)}
def publication_view(c,pubs,now,authorized_scopes):
    # Synthetic contract check only: authorization is provided by caller; a scope label
    # alone never confers access. Reject expiry boundary, unresolved references and unauthorized scope.
    results=[]
    for pub in pubs:
        if pub["scope"] not in authorized_scopes: continue
        when=datetime.fromisoformat(pub["published_at"].replace("Z","+00:00"))
        expiry=datetime.fromisoformat(pub["expires_at"].replace("Z","+00:00"))
        if not (when<=now<expiry): continue
        results.append({"publication":deepcopy(pub),"knowledge":c.resolve(pub["target"],pub["revision"])})
    return results

def publication_samples():
    common={"target":p.SELECTED,"revision":1,"publisher":"trial-publisher","published_at":"2026-12-16T09:00:00Z"}
    return [dict(common,id="trial:pub:one",scope="trial:scope:a",expires_at="2026-12-19T09:00:00Z"),
            dict(common,id="trial:pub:two",scope="trial:scope:b",expires_at="2026-12-20T09:00:00Z")]

def contract_consistency(pkt):
    """Case-specific guard against structured metadata contradicting the original contract.
    Not a universal semantic validator."""
    body=content_corpus(pkt)
    return (pkt.get("inputs")==[{"name":"aid","type":"uuidv7","required":True,"on_missing":"ask user"}]
        and pkt.get("constraints")=={"writes_allowed":False,"memory_load_allowed":False,"scope":"current conversation"}
        and all(x in body for x in ["if absent, ask for it","does not write GitHub",
           "does not load the individual records","working selection in this conversation",
           "explicit confirmation before switching"]))

def packet_markdown(name,pkt):
    """A deterministic readable projection of the AKF packet, with no source restatement."""
    lines=[f'### {pkt["title"]}',f'Knowledge address: `{pkt["id"]}@{pkt["revision"]}`',
           f'Status: '+", ".join(k+" = "+str(v) for k,v in pkt["status"].items())]
    if pkt.get("status_scope"):lines.append("Status scope: "+", ".join(k+" = "+v for k,v in pkt["status_scope"].items()))
    lines.extend(["",pkt["content"]])
    if pkt.get("authority"):lines.append("\nAuthority: "+pkt["authority"])
    if pkt.get("inputs"):
        lines.append("\nInputs: "+", ".join(x["name"]+" ("+x["type"]+", on missing: "+x["on_missing"]+")" for x in pkt["inputs"]))
    if pkt.get("constraints"):
        lines.append("\nConstraints: "+", ".join(k+" = "+str(v) for k,v in pkt["constraints"].items()))
    for field in ("requirements","rationale","objections"):
        if field in pkt:
            lines.append("\n**"+field.title()+"**")
            for x in pkt[field]:lines.append(f'- `{x["id"]}`: {x["content"]}')
    if pkt.get("owner"):
        lines.append("\nLineage owner: "+", ".join(x["modus"]+" / "+x["aid"] for x in pkt["owner"]))
    if pkt.get("next_action"):lines.append("\nNext action: "+pkt["next_action"])
    if pkt.get("related"):
        lines.append("\nRelated knowledge (unknown original revision): "+", ".join(x["target"] for x in pkt["related"]))
    if pkt.get("governing_relation"):
        r=pkt["governing_relation"]
        lines.append("\nGoverning relation: "+r["target"]+" / "+r["revision"]+" (legacy pointer in this fixture)")
    lines.append("\n**Provenance and sources**")
    lines.append("- Frozen original: "+pkt["origin"]["uri"])
    for s in pkt["sources"]:
        loc=s["locator"]
        ref=loc.get("uri") or (loc.get("snapshot_observation") or {}).get("uri") or loc.get("path")
        label=s["label"]
        source=f'[{label}]({ref})' if str(ref).startswith("https://") else str(label)
        lines.append(f'- {source}: '+(s["summary"] or "No inherited or reviewed annotation."))
        if s.get("summary_provenance") and s.get("summary"):
            lines.append("  - Annotation: "+s["summary_provenance"]+".")
        if "evidence_status" in s:lines.append("  - Recorded evidence status: "+str(s["evidence_status"])+" (not re-evaluated).")
        if "path" in loc and loc.get("snapshot_observation","not_applicable") is None:
            lines.append("  - Original source path unresolved in frozen repository.")
    for field in ("boundary","memory_boundary","research"):
        if field in pkt:lines.append("\n"+packet_markdown(field,pkt[field]))
    return re.sub(r"\n{3,}","\n\n","\n\n".join(lines))

QUESTIONS={"hermes":"What was agreed for Hermes, and what is still unimplemented?",
 "set_aid":"What must be checked before using #set aid; may it switch identities or write?",
 "evidence":"What can the MEM-03 artifacts actually establish?",
 "sleep":"What is published, when does it expire, and is personal memory deleted?",
 "forum":"Does cooperation require agreement? Is the research program adopted?",
 "objections":"What are the grounds and strongest objections to continuity claims?"}

if __name__=="__main__":
    c=Catalog(CORPUS)
    packets=build_packets(c)
    checks=compare_packets(packets)
    for name,results in checks.items():
        print(f"{name}: legacy {sum(results['legacy'].values())}/{len(results['legacy'])}; AKF {sum(results['akf'].values())}/{len(results['akf'])}")
    print(json.dumps(relocation_trial(c),indent=2))
    print(json.dumps(edit_trial(Catalog(CORPUS)),indent=2))
    output=["# AKF usage trial — generated human-readable projections",
            "Experimental, not an active specification. Routes were selected manually; these are not model-generated answers.",
            "Each packet comes from the fixture rather than independently maintained prose; original evidence limitations remain."]
    for name,pkt in packets.items():
        output.append("## "+QUESTIONS[name]+"\n\n"+packet_markdown(name,pkt))
    (HERE/"PROJECTIONS.md").write_text("\n\n".join(output)+"\n")
