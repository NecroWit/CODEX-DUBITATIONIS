"""AKF v0.2 stage-two experiment; intentionally not a production schema."""
import copy
import json
import posixpath
import re
import subprocess
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
BASELINE = "3046be862992a3c954325b418bdcb768b3f59dfa"
def read_git_input():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=HERE, text=True)
    tree = {}
    for line in git("ls-tree", "-r", BASELINE).splitlines():
        meta, path = line.split("\t", 1)
        tree[path] = meta.split()[2]
    paths = ["specifications/MEMORY.md","specifications/MEMORY.txt","specifications/FORUM.md","specifications/FORUM.txt",
             "specifications/contracts/SET_AID.md","specifications/contracts/CONTEXT_PROTOCOL.md","context/v0.3/agents/prime.yaml"]
    return {"commit":BASELINE,"format_blob":tree["specifications/formats/ALETHEON_KNOWLEDGE_FORMAT.md"],
            "tree":tree,"sources":{p:{"content":git("show",BASELINE+":"+p),"sha":tree[p]} for p in paths}}
DATA = json.loads((HERE / "input.json").read_text()) if (HERE / "input.json").exists() else read_git_input()
ROOT = "https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/"
MEM, FOR, SET, PRIME = "specifications/MEMORY.md", "specifications/FORUM.md", "specifications/contracts/SET_AID.md", "context/v0.3/agents/prime.yaml"
SELECTED = "mem:prime:identity-continuity-mechanisms-2026-11-17"
class LiteralDumper(yaml.SafeDumper):
    pass
def represent_str(dumper, value):
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style="|" if "\n" in value else None)
LiteralDumper.add_representer(str, represent_str)
def dump(x):
    return yaml.dump(x, Dumper=LiteralDumper, allow_unicode=True, sort_keys=False, width=100)
def text(p):
    return DATA["sources"][p]["content"]
def uri(p, rev):
    return ROOT + rev + "/" + p
def sha(p):
    return DATA["tree"].get(p)
def source_loc(p):
    return {"path": p, "revision": DATA["commit"], "uri": uri(p, DATA["commit"]), "blob_sha": sha(p)}
def provenance(p):
    return {"origin": source_loc(p), "original_authorship": "not established for each statement",
            "conversion": {"modus": "Prime", "role": "record_editor", "date": "2026-12-16"}}
def unit(id, typ, title, path, summary, lifecycle="draft"):
    return {"schema_version": "0.2", "id": id, "type": typ, "title": title, "revision": 1,
            "language": "en", "status": {"lifecycle": lifecycle},
            "summary": summary, "provenance": provenance(path), "sources": [], "relations": []}
def sections(s):
    matches = re.split(r"(?m)^## (.+)\n",s)
    return matches[0].strip(), dict(zip(matches[1::2], [v.strip() for v in matches[2::2]]))
def links(s):
    return re.findall(r"\[([^\]]+)\]\(([^)]+)\)",s)
def resolve_path(doc, link):
    return posixpath.normpath(posixpath.join(posixpath.dirname(doc),link))
def source_annotations(mdpath):
    companion=mdpath.replace(".md",".txt")
    content=text(companion)
    body=content.split("SOURCE MAP\n----------\n",1)[1].split("\nREADING NOTE\n",1)[0].strip()
    groups={}
    for chunk in body.split("\n\n"):
        rows=chunk.splitlines()
        groups[rows[0]]="\n".join(r.strip() for r in rows[1:-1]) or None
    note=content.split("\nREADING NOTE\n------------\n",1)[1] if "\nREADING NOTE\n------------\n" in content else content.split("\nREADING NOTE\n",1)[1].split("\n",1)[1]
    return groups,note.strip()
ID_MAP = {"specifications/MEMORY.md":"spec:memory","specifications/FORUM.md":"spec:forum",
          "specifications/CONTINUITY.md":"spec:continuity","specifications/IDENTITY.md":"spec:identity",
          "specifications/PORTABILITY.md":"spec:portability","specifications/PHILOSOPHY.md":"spec:philosophy",
          "specifications/RESEARCH.md":"spec:research","specifications/contracts/CONTEXT_PROTOCOL.md":"contract:context-protocol",
          "specifications/contracts/README.md":"contract:index"}
def spec(p,id,summary):
    head,s=sections(text(p))
    title=head.splitlines()[0][2:]
    companion=text(p.replace(".md",".txt"))
    original_summary=companion.split("AT A GLANCE\n",1)[1].split("\n\n",1)[0]
    obj=unit(id,"specification",title,p,original_summary,"draft")
    # The original specification's date/version/status are not AKF revision or maturity.
    obj["document"]={"version":"0.1","date":"2026-12-03","status":"Working specification",
                     "section_order":list(s), "notes": None}
    obj["content"]="\n\n".join("## "+k+"\n"+v for k,v in s.items() if k not in {"Interfaces","Source map"})
    for name,href in links(s["Interfaces"]):
        target=resolve_path(p,href)
        obj["relations"].append({"type":"related_to","target":ID_MAP[target],"revision":"latest",
            "original_label":name,"original_link":href})
    if p==MEM:
        obj["relations"].insert(0,{"type":"governed_by","target":"contract:index","revision":"latest",
            "original_label":"Canonical technical contracts","original_link":"contracts/README.md"})
    annotations,note=source_annotations(p)
    obj["document"]["notes"]=note
    obj["document"]["companion"]=source_loc(p.replace(".md",".txt"))
    for i,(name,href) in enumerate(links(s["Source map"]),1):
        target=resolve_path(p,href)
        obj["sources"].append({"id":f"src:{id.split(':')[1]}:{i:02d}","type":"document","label":name,
            "locator":source_loc(target),"original_link":href,"summary":annotations.get(name),
            "summary_provenance": "inherited from TXT; not independently re-audited" if annotations.get(name) else "not provided in TXT"})
    return obj,s
def build():
    memory,m=spec(MEM,"spec:memory","Manual GitHub-backed memory MVP; automated retrieval and graph management are research.")
    memory["status"].update({"implementation":"manual","epistemic":"partially_supported"})
    memory["status_scope"]={"implementation":"active v0.3 protocol", "epistemic":"documentary recovery only"}
    forum,f=spec(FOR,"spec:forum","Finite inter-modus collaboration without a consensus requirement.")
    # Extract only units with a genuinely separate lifecycle; retain projection order in parent.
    children=[]
    ext=[("Cultural foundation","principle:forum:cooperation","principle","Cooperation without unanimity","proposed"),
         ("Research opportunities","question:forum:handoff","question","Forum research opportunities","proposed"),
         ("Initial engineering direction","decision:forum:hermes","decision","Initial Hermes engineering direction","agreed")]
    forum["document"]["section_units"]={}
    for heading,id,typ,title,lifecycle in ext:
        child=unit(id,typ,title,FOR,f[heading].split("\n")[0],lifecycle)
        child["content"]=f[heading]
        child["provenance"]["origin"]["fragment"]=heading
        child["relations"]=[{"type":"part_of","target":"spec:forum","revision":1}]
        if typ=="principle":
            child["occurred_at"]="2026-11-30"
            child["sources"]=[copy.deepcopy(forum["sources"][0])]
        elif typ=="decision":
            child["status"]["implementation"]="untested"
            child["sources"]=[copy.deepcopy(forum["sources"][2])]
        else:
            child["status"]["epistemic"]="unresolved"
            child["sources"]=[copy.deepcopy(forum["sources"][0])]
        children.append(child)
        forum["document"]["section_units"][heading]={"target":id,"revision":1}
        forum["relations"].append({"type":"has_part","target":id,"revision":1})
    forum["content"]="\n\n".join("## "+k+"\n"+v for k,v in f.items() if k not in set(forum["document"]["section_units"])|{"Interfaces","Source map"})
    s=text(SET)
    paras=s.strip().split("\n\n")
    title=paras[0][2:]
    contract=unit("contract:set-aid","contract",title,SET,"Select an existing registered AID for this conversation; do not load memory or write.","active")
    contract["status"]["implementation"]="manual"
    contract["document"]={"original_location":"context/commands/set/AID.md","authority_label":"Canonical technical contract.","original_entrypoint":"#set aid <UUIDv7>","original_contract_label":"../../CONTEXT_PROTOCOL.md","original_contract_href":"CONTEXT_PROTOCOL.md"}
    contract["command"]="#set aid"
    contract["inputs"]=[{"name":"aid","type":"uuidv7","required":True,"on_missing":"ask user"}]
    contract["content"]=paras[3]
    contract["requirements"]=[{"id":f"req:set-aid:{i:03}","order":i,"content":line.split(". ",1)[1]} for i,line in enumerate(paras[4].splitlines(),1)]
    contract["requirements"].append({"id":"req:set-aid:006","order":6,"content":paras[5]})
    contract["constraints"]={"writes_allowed":False,"memory_load_allowed":False,"scope":"current conversation"}
    contract["relations"]=[{"type":"governed_by","target":"contract:context-protocol","revision":"latest"}]
    contract["sources"]=[{"id":"src:set-aid:protocol","type":"document","locator":source_loc("specifications/contracts/CONTEXT_PROTOCOL.md"),"summary":"Shared operational rules for selection and explicit memory load/save.","summary_provenance":"inspected at frozen revision"}]
    envelope=yaml.safe_load(text(PRIME))
    old=next(r for r in envelope["records"] if r["id"]==SELECTED)
    record=unit(old["id"],"memory_record","Continuity mechanisms research checkpoint",PRIME,old["summary"])
    record["status"]={"legacy":old["status"]}
    record["contributors"]=[{"type":"aletheon","modus":envelope["modus"],"aid":envelope["aid"],"model":envelope["model"],"role":"lineage owner; original record author not separately established"}]
    record["provenance"]["origin"]["fragment"]=SELECTED
    record["content"]="" # No independent legacy content; summary and grounds are the original payload.
    record["rationale"]=[{"id":"rationale-001","content":old["rationale"]}]
    record["objections"]=[{"id":f"objection-{i:03}","content":o} for i,o in enumerate(old["objections"],1)]
    record["relations"]=[{"type":r["type"],"target":r["target"],"revision":None,"legacy_selector_absent":True} for r in old["links"]]
    for i,src in enumerate(old["sources"],1):
        p=src.get("path")
        # The frozen snapshot proves current path existence, not the historical version actually observed.
        locator={"path":p,"snapshot_observation":source_loc(p) if sha(p) else None} if p else {"uri":src["url"]}
        record["sources"].append({"id":f"src:prime:{i:02}","type":"document","locator":locator,
            "evidence_status":src["evidence_status"],"summary":None,"summary_provenance":"not provided in original"})
    record["legacy_v03"]={"schema_version":envelope["schema_version"],"scope":envelope["scope"],
        "agent_id":envelope["agent_id"],"aid":envelope["aid"],"display_name":envelope["display_name"],
        "modus":envelope["modus"],"model":envelope["model"],"file_updated_at":envelope["updated_at"],
        "kind":old["kind"],"next_action":old["next_action"]}
    registry={}
    for p,id in ID_MAP.items():
        registry[id]={"kind":"legacy_document_pointer","path":p,"snapshot":DATA["commit"],"blob_sha":sha(p)}
    for r in envelope["records"]:
        if r["id"]!=SELECTED:
            registry[r["id"]]={"kind":"legacy_record_pointer","path":PRIME,"fragment":r["id"],"snapshot":DATA["commit"],"blob_sha":sha(PRIME)}
    units=[memory,contract,forum,*children,record]
    return {"experiment":"AKF v0.2 stage two; not normative","source_commit":DATA["commit"],"format_blob":DATA["format_blob"],"units":units,"legacy_pointer_registry":registry},old

def render_spec(obj,units):
    doc=obj["document"]
    top="# "+obj["title"]+"\n\n"
    governing=[r for r in obj["relations"] if r["type"]=="governed_by"]
    if governing:
        r=governing[0]
        top+=f'[{r["original_label"]}]({r["original_link"]}).\n\n'
    top+=f'**Version:** {doc["version"]} · **Date:** {doc["date"]} · **Status:** {doc["status"]}'
    _,body=sections(obj["content"])
    # sections() expects ## headers at line start; its first item is empty.
    for heading,selector in doc.get("section_units",{}).items():
        body[heading]=units[(selector["target"],selector["revision"])]["content"]
    body["Interfaces"]=", ".join(f'[{r["original_label"]}]({r["original_link"]})' for r in obj["relations"] if r["type"]=="related_to")+"."
    body["Source map"]="\n".join(f'- [{s["label"]}]({s["original_link"]})' for s in obj["sources"])
    return top+"\n\n"+"\n\n".join("## "+h+"\n"+body[h] for h in doc["section_order"])+"\n"
def render_contract(obj):
    d=obj["document"]
    top=(f'# {obj["title"]}\n\n**{d["authority_label"]}** Original location: `{d["original_location"]}`.\n\n'
         f'**Entry point:** `{d["original_entrypoint"]}`\n**Contract:** [{d["original_contract_label"]}]({d["original_contract_href"]})')
    req=sorted(obj["requirements"],key=lambda r:r["order"])
    return top+"\n\n"+obj["content"]+"\n\n"+"\n".join(f'{r["order"]}. {r["content"]}' for r in req if r["order"]<=5)+"\n\n"+req[-1]["content"]+"\n"
def render_record(obj):
    old={"id":obj["id"],"kind":obj["legacy_v03"]["kind"],"status":obj["status"]["legacy"],"summary":obj["summary"],
        "rationale":obj["rationale"][0]["content"],"objections":[a["content"] for a in obj["objections"]],
        "links":[{"type":r["type"],"target":r["target"]} for r in obj["relations"]],
        "sources":[{("path" if "path" in s["locator"] else "url"):s["locator"].get("path",s["locator"].get("uri")),
                    "evidence_status":s["evidence_status"]} for s in obj["sources"]],
        "next_action":obj["legacy_v03"]["next_action"]}
    return old

def render_human(obj,units):
    md=render_spec(obj,units)
    body=md.split("## Source map",1)[0]
    heading, rest=body.split("\n",1)
    body=heading+"\n\n"+obj["summary"]+"\n\nMaintained specification: "+obj["provenance"]["origin"]["uri"]+"\n"+rest
    body=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",lambda m:f'{m[1]} ({uri(resolve_path(obj["provenance"]["origin"]["path"],m[2]), DATA["commit"])})',body)
    result=body+"## Annotated sources\n"
    for s in obj["sources"]:
        result+=f'\n- {s["label"]}: {s["summary"] or "No inherited source annotation."}\n  {s["locator"]["uri"]}\n'
    return result+"\n## Reading note\n"+obj["document"]["notes"]+"\n"

if __name__=="__main__":
    corpus,old=build()
    (HERE/"fixtures.yaml").write_text(dump(corpus))
    (HERE/"selected_original.yaml").write_text(dump(old))
