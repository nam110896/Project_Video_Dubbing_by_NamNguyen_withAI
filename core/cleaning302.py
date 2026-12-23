"""Versioned, offline transcript cleaning. Imported rules are data, never executable code."""
import json
import math
import re
import time
import unicodedata
import hashlib
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from config.settings import DATA, digest
from .subtitle_manager import atomic, stamp

ROOT = DATA / "Studio21" / "Dictionary" / "Cleaning"
PACK = Path(__file__).with_name("cleaning_rules302.json")
MODES = ("safe", "balanced", "deep")
# These narrowly scoped literals receive automatic fixes after corpus and
# negative-case checks. Other imported rules remain visible for review.
TRUSTED = set("P023 P024 P025 P026 P029 P031 P032 P036 P042 P043 P060 P069 P108 P110 P123 P178 P188 P248 P249 P267 P279 P331 P333 P369 P374 P380 P391 P405 P427 P501 P528 P551 P600 P610 P676 P680 P723 P725 P729 P759 P804 P828".split())
ACTIONS = {"AUTO_FIX", "AUTO_FIX_GUARDED", "AUTO_DROP", "AUTO_DROP_GUARDED", "REVIEW", "VALIDATE"}
BOUNDARY = r"(?i)(?<!\w)"
END = r"(?!\w)"
TOKEN = re.compile(r"[^\W_]+", re.UNICODE)
FOREIGN = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0400-\u052f]")
NEG = {"không","chẳng","chưa","đừng","chớ","chả","not","no","never"}
NOISE = re.compile(r"(?i)https?://|www\.|\bbit\.ly/|\[\s*không rõ\s*\]|[§‡®©¬¤]|[a-z]+\d|\d+[a-z]")
PROTECTED_DEFAULT = ("muôn đời","thây người","khôn ngoan","có thể lây","con sông","thuộc về","người câm","nghỉ lễ","ở yên","có thế","cần thận trọng","tắt cả","tôi mật","tôi nay","cô tình")


def normalize(s):
    return "\n".join(re.sub(r"[ \t]{2,}", " ", line.strip()) for line in unicodedata.normalize("NFC",s).split("\n")).strip()


def norm(s):
    return normalize(s).casefold().rstrip(".…").strip()


def literal(pattern):
    """Accept only the workbook's bounded literal words and phrases. No arbitrary regex."""
    if not pattern.startswith(BOUNDARY) or not pattern.endswith(END):
        return None
    body = pattern[len(BOUNDARY):-len(END)].replace(r"\s+", " ").replace(r"\ ", " ")
    if not body or len(body)>160 or not re.fullmatch(r"[^\W_]+(?: [-'’]?[^\W_]+)*",body):
        return None
    return body


def rule_record(values):
    def val(i): return values[i] if i<len(values) and values[i] is not None else ""
    rid, action, pattern = str(val(1)),str(val(3)),str(val(5))
    if not re.fullmatch(r"P\d{3,6}",rid) or action not in ACTIONS or len(pattern)>1000:
        raise ValueError("Quy tắc không hợp lệ • "+rid)
    def count(i):
        try:return max(0,int(val(i)))
        except (TypeError,ValueError):return 0
    return dict(id=rid,category=str(val(2)),action=action,kind=str(val(4)),pattern=pattern,
                old=literal(pattern),new=str(val(6)),condition=str(val(7)),warning=str(val(8)),
                priority=str(val(14)),candidates=count(15),matched=count(16),different=count(17),episodes=count(18))


def xlsx_rows(path,sheet="Quy_tac_Python"):
    """Read only workbook values using the standard library (works in old installer).
    No formulas, macros, external references or executable expressions."""
    with ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist())>80*1024**2:
            raise ValueError("Excel quá lớn (giới hạn 80 MB giải nén).")
        def xml(name):
            return ET.fromstring(z.read(name))
        ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        sheets=xml("xl/workbook.xml").findall(".//m:sheet",ns)
        target=next((s for s in sheets if s.get("name")==sheet),None)
        if target is None:raise ValueError("Thiếu sheet "+sheet)
        key=target.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        relation=next((r for r in xml("xl/_rels/workbook.xml.rels") if r.get("Id")==key),None)
        if relation is None or relation.get("TargetMode")=="External":raise ValueError("Sheet không hợp lệ.")
        name=relation.get("Target","")
        name=name.lstrip("/") if name.startswith("/") else "xl/"+name
        if name not in z.namelist():raise ValueError("Thiếu dữ liệu sheet.")
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strings=["".join(t.text or "" for t in si.findall(".//m:t",ns)) for si in xml("xl/sharedStrings.xml")]
        for row in xml(name).findall(".//m:sheetData/m:row",ns):
            values=[None]*32
            for c in row.findall("m:c",ns):
                label=re.match("[A-Z]+",c.get("r",""))
                if not label:continue
                col=0
                for ch in label[0]:col=col*26+ord(ch)-64
                if col>32:continue
                t=c.get("t")
                value=c.findtext("m:v",default="",namespaces=ns)
                if t=="s":value=strings[int(value)]
                elif t=="inlineStr":value="".join(x.text or "" for x in c.findall(".//m:t",ns))
                values[col-1]=value
            yield values


def import_xlsx(path):
    rows=[rule_record(r) for r in xlsx_rows(path) if re.fullmatch(r"P\d{3,6}",str(r[1]))]
    if not rows or len(rows)>5000 or len({r["id"] for r in rows})!=len(rows):
        raise ValueError("Excel trống, trùng ID hoặc quá 5.000 quy tắc.")
    return rows


def bundled():
    return json.loads(PACK.read_text("utf8"))


def read_pack(root=ROOT):
    p=root/"rules.json"
    return json.loads(p.read_text("utf8")) if p.exists() else bundled()


def save_pack(pack,root=ROOT):
    p=root/"rules.json"
    if p.exists():
        atomic(root/"Backups"/f"rules-{time.time_ns()}.json",p.read_text("utf8"))
    atomic(p,json.dumps(pack,ensure_ascii=False,indent=2))


def import_pack(path,root=ROOT):
    rules=import_xlsx(path)
    base=read_pack(root)
    # Never carry automatic approval over to a changed pattern. Automatic trust
    # is limited to the exact bundled records and checked evidence.
    base.update(rules=rules,source=Path(path).name)
    save_pack(base,root)
    return base


def restore_pack(root=ROOT):
    backups=sorted((root/"Backups").glob("*.json"))
    if not backups:raise ValueError("Chưa có bản sao.")
    pack=json.loads(backups[-1].read_text("utf8"))
    save_pack(pack,root)
    return pack


def snapshot(mode="balanced", names="", root=ROOT):
    pack=read_pack(root)
    mode=mode if mode in MODES else "balanced"
    # The project name list contains wrong = correct pairs; protect the right side.
    project=[x.partition("=")[2].strip() or x.strip() for x in names.splitlines() if x.strip()]
    return dict(mode=mode,pack=pack,protect=sorted(set(PROTECTED_DEFAULT+tuple(pack.get("protected",[]))+tuple(project))))


def enriched(pack):
    from .rules314 import EXTRA
    ids={r['id'] for r in pack['rules']}
    return dict(pack,rules=pack['rules']+[r.copy() for r in EXTRA if r['id'] not in ids])


def snapshot314(mode="balanced", names="", root=ROOT):
    from . import user_filters
    cfg=snapshot(mode,names,root)
    lists=[]
    for i,name in enumerate(user_filters.FILES):
        path=user_filters.DIRECTORY/name
        text=user_filters.load(path) if path.exists() else user_filters.DEFAULTS[i]
        lists.append([line.strip().casefold() if i else line.strip() for line in text.splitlines() if line.strip()])
    return dict(cfg,pack=enriched(cfg['pack']),revision314=True,review315=True,preverify316=True,pairs317=True,group3110=True,filters314=lists)


def policy(m):
    from .subtitle_manager import atomic  # no UI import needed
    if getattr(m,"restarting",None):
        saved=json.loads(Path(m.restarting).read_text("utf8"))
        return saved.get("args",{}).get("cleaning302")
    if getattr(m,"background30",False) and "cleaning302" in m.cfg:
        return m.cfg["cleaning302"]
    control=getattr(m.options,"cleaning302",None)
    return snapshot314(control.currentData() if control else "balanced",m.editor.names)


def case_like(old,new):
    if old.isupper(): return new.upper()
    if old.islower(): return new.lower()
    if old[0].isupper() and old[1:].islower(): return new[:1].upper()+new[1:]
    if old.istitle(): return new.title()
    return old  # mixed-case identifiers are protected


def check_rows(rows):
    last=-1
    ids=set()
    for i,r in enumerate(rows,1):
        a,b=r["start"],r["end"]
        if not (math.isfinite(a) and math.isfinite(b) and 0<=a<b and a>=last):
            raise ValueError(f"Thanh lọc • Timeline không hợp lệ ở dòng {i}.")
        if "id" in r:
            if r["id"] in ids:raise ValueError(f"Thanh lọc • ID trùng {r['id']}.")
            ids.add(r["id"])
        if r["speaker"] not in ("A","B","C"):raise ValueError(f"Thanh lọc • Vai không hợp lệ dòng {i}.")
        last=a


def tokens(s):
    return TOKEN.findall(s.casefold())


def protected_signature(s):
    return (re.findall(r"\d+(?:[.,]\d+)?",s),[w for w in tokens(s) if w in NEG])


def risk(a,b):
    return protected_signature(a)!=protected_signature(b)


def match_protected(text, protected):
    t=norm(text)
    return any(re.search(r"(?<!\w)"+re.escape(norm(p))+r"(?!\w)",t) for p in protected if p)


def rule_index(pack):
    # One longest-first bounded regex, assembled exclusively from escaped literal
    # strings. No user-provided regex is executed; duplicates/conflicts stay review-only.
    idx=defaultdict(list)
    for r in pack["rules"]+pack.get("custom",[]):
        old=r.get("old")
        if old and len(old)<=160 and r.get("new") and len(r["new"])<=200:
            idx[old.casefold()].append(r)
    pat=r"(?<!\w)(?:"+"|".join(re.escape(x) for x in sorted(idx,key=lambda x:(-len(x),x)))+r")(?!\w)"
    return idx,re.compile(pat,re.I) if idx else None


def safe_rule(r, trusted):
    return (r["id"] in TRUSTED and trusted.get(r["id"])==r and r["action"]=="AUTO_FIX"
            and r.get("matched",0)==r.get("candidates",0)>0 and not r.get("different")) or (
            r.get("approved") is True and r.get("action")=="AUTO_FIX" and not r.get("different") and r.get("id","").startswith("U-"))


def analyze(rows, cfg, *, merge=True, noise=True, job=None, continuous_ocr=False):
    """Return single-row decisions with reasons, plus optional duplicate groups.
    Automatic edits preserve ID, timestamp, role and untouched fields. All
    uncertain deletion/merge requests are suggestions, never automatic."""
    check_rows(rows)
    pack=cfg["pack"]; mode=cfg["mode"]
    idx,rx=rule_index(pack)
    baseline={r["id"]:r for r in bundled()["rules"]}
    builtin={k:v for k,v in baseline.items() if k in TRUSTED}
    # The 66 nonliteral workbook patterns were supplied with the source pack.
    # Only exact bundled patterns execute, as detection only. Imported changes
    # cannot introduce arbitrary regex execution.
    detectors=[]
    for r in pack["rules"]:
        original=baseline.get(r["id"])
        if not r.get("old") and r["kind"]=="REGEX" and original and r["pattern"]==original["pattern"] and r["id"] not in {"P004","P005","P006","P007","P008","P010"}:
            detectors.append((r,re.compile(original["pattern"])))
    protect=cfg["protect"]
    decisions=[]
    for i,row in enumerate(rows):
        if job and i%100==0:job.check()
        text=normalize(row["text"])
        codes=[];flags=[];proposals=[]
        new=text
        if text!=row["text"]:codes.append("P002/P003")
        if not text:
            decisions.append(dict(group=[row],best=None,apply=True,codes=["P004"],flags=[],suggestion=""));continue
        if cfg.get("review315") and not FOREIGN.search(text):
            from .context315 import dense, uncertain_phrase, DENSE, CONTEXT
            if noise and dense(text):
                flags.append(DENSE)
            if uncertain_phrase(text):
                flags.append(CONTEXT)
            if flags:
                decisions.append(dict(group=[row],best=row,apply=False,codes=[],flags=flags,
                                      suggestion="",proposed=None,review315=True))
                continue
        locked314=cfg.get("revision314") and (row.get("anchor") or row.get("bo_locked"))
        if not locked314 and not FOREIGN.search(text) and rx:
            locked=None
            def replace(m):
                nonlocal locked
                key=m[0].casefold()
                rs=idx.get(key,[])
                choices={r["new"].casefold() for r in rs}
                if not rs:return m[0]
                r=next((v for v in rs if safe_rule(v,builtin)),rs[0])
                proposed=case_like(m[0],r["new"])
                if len(choices)!=1:
                    flags.append("Xung đột "+"/".join(x["id"] for x in rs));return m[0]
                if locked is None:locked=match_protected(text,protect)
                permitted=(mode!="safe" and safe_rule(r,builtin) and not risk(m[0],proposed)
                           and not locked)
                if permitted:
                    codes.append(r["id"]);return proposed
                flags.append(r["id"]+" • "+r["action"])
                proposals.append((m[0],proposed))
                return m[0]
            new=rx.sub(replace,text)
        if not FOREIGN.search(text) and len(text)<=2000:
            for r,pattern in detectors:
                if pattern.search(text):
                    flags.append(r["id"]+" • "+r["action"])
                    if r.get("new"):proposals.append((pattern.search(text)[0],r["new"]))
        if noise:
            if len(text)<3 or re.fullmatch(r"[\d\s.,:%+\-]+",text) or NOISE.search(text) or not any(c.isalnum() for c in text):
                flags.append("P005–P011 • Kiểm tra nhiễu")
            units=tokens(text)
            if len(units)>=3 and sum(len(w)==1 for w in units)>=len(units)*.75: flags.append("P009 • Ký tự rời")
        if row.get("confidence",1)<.8 or row.get("incomplete"):flags.append("OCR • Tin cậy thấp")
        if row.get("cleaning_ai_flag"):flags.append(row["cleaning_ai_flag"])
        if len(text.split())>=5 and len(text.split())/(row["end"]-row["start"])>5:flags.append("P018 • TTS dài")
        if new!=row["text"]:
            best=dict(row,text=new)
        else:best=row
        if any(x[0]!=x[1] for x in proposals):
            # Show candidate(s) but do not apply implicitly.
            hint="; ".join(a+" → "+b for a,b in dict.fromkeys(proposals) if a!=b)
        else:hint=""
        # Only unambiguous literal replacement candidates may be applied manually.
        proposed=new
        for a,b in dict.fromkeys(proposals):
            if a and b and chr(92) not in b and "(gợi ý)" not in b:
                proposed=re.sub(r"(?<!\w)"+re.escape(a)+r"(?!\w)",lambda _:b,proposed)
        decisions.append(dict(group=[row],best=best,apply=best!=row,codes=list(dict.fromkeys(codes)),flags=list(dict.fromkeys(flags)),suggestion=hint,proposed=proposed))
    if cfg.get("revision314") and mode!="safe":
        from .restore314 import restore
        decisions=restore(decisions,cfg,merge,noise,job)
    elif merge and continuous_ocr and mode!="safe":
        grouped=[]
        for d in decisions:
            prev=grouped[-1] if grouped else None
            if prev and prev["best"] and d["best"]:
                a,b=prev["best"],d["best"]
                left,right=prev["group"][0],d["group"][0]
                if (a["speaker"]==b["speaker"] and abs(a["end"]-b["start"])<=.001 and
                    b["start"]-left["end"]<=5 and left["text"]==right["text"] and a["text"]==b["text"] and
                    a.get("status")=="ocr" and b.get("status")=="ocr" and not any(r.get("bo_locked") or r.get("anchor") for r in (a,b))):
                    prev["group"]+=d["group"]
                    prev["best"]=dict(a,end=b["end"])
                    prev["codes"].append("P015 • OCR liên tục")
                    prev["apply"]=True
                    prev["flags"]=list(dict.fromkeys(prev["flags"]+d["flags"]))
                    continue
            grouped.append(d)
        decisions=grouped
    if merge:
        # Only consecutive cues, anchored to FIRST end; never chain across a different cue.
        for i in range(1,len(decisions)):
            a,b=decisions[i-1],decisions[i]
            if not a["best"] or not b["best"]:continue
            x,y=a["best"],b["best"]
            if x["speaker"]!=y["speaker"] or y["start"]-a["group"][0]["end"]>5:continue
            if risk(x["text"],y["text"]):
                from .finishing import stray_digit
                if stray_digit(x["text"],y["text"]) or stray_digit(y["text"],x["text"]):b["flags"].append("P016 • Chữ số nghi nhiễu, kiểm tra câu trước")
                continue
            u,v=norm(x["text"]),norm(y["text"])
            if not u or not v:continue
            if u==v:code="P015"
            elif u in v or v in u:code="P017"
            elif len(u)>=8 and len(v)>=8 and SequenceMatcher(None,u,v,autojunk=False).ratio()>=.70:code="P016"
            else:continue
            b["flags"].append(f"{code} • Tương tự câu trước {stamp(x['start'])}; kiểm tra cùng lượt nói")
    if merge and cfg.get("pairs317"):
        if cfg.get("group3110"):from .duplicates3110 import flag_pairs
        else:from .duplicates317 import flag_pairs
        flag_pairs(decisions)
    return decisions


def result(decisions):
    return [d["best"] for d in decisions if d["best"] is not None]


def focus(decisions):
    return {i for i,d in enumerate(d for d in decisions if d["best"] is not None)
            if any(not f.startswith("P018") for f in d["flags"])}


def doubtful(d):
    """Review marks that ask for a decision, unlike speed or confidence hints."""
    return any(f.startswith("OCR-") for f in d["flags"])


def report(root,stage,decisions,cfg):
    if not root:return
    from .subtitle_manager import transcript_txt
    folder=Path(root)/"Cleaning"
    key=digest(cfg)[:16]
    if not (folder/f"rules-{key}.json").exists():atomic(folder/f"rules-{key}.json",json.dumps(cfg,ensure_ascii=False))
    original=folder/(stage+"-original.txt")
    if not original.exists():transcript_txt(original,[r for d in decisions for r in d["group"]])
    records=[]
    for d in decisions:
        if d["flags"] or d["apply"]:
            r=d["group"][0]; b=d["best"]
            records.append(dict(id=r.get("id"),start=r["start"],end=r["end"],before=r["text"],after=b["text"] if b else None,
                                members=[dict(id=x.get("id"),start=x["start"],end=x["end"],text=x["text"]) for x in d["group"]],rules=d["codes"],review=d["flags"],suggestion=d["suggestion"],
                                **({"similarity":round(d["score3110"],4)} if "score3110" in d else {})))
    data=dict(stage=stage,version=key,total=sum(len(d["group"]) for d in decisions),changed=sum(d["apply"] for d in decisions),flagged=sum(bool(d["flags"]) for d in decisions),records=records)
    atomic(folder/(stage+"-report.json"),json.dumps(data,ensure_ascii=False,indent=2))
    atomic(folder/(stage+"-review.txt"),"\n".join(f"{r['id'] or '-'} | {stamp(r['start'])} | {r['before']} → {r['after'] or '[rỗng]'} | {'; '.join(r['rules']+r['review'])} | {r['suggestion']}" for r in records))


def learned(before,after,source,root=ROOT):
    """Learn candidates from cues with identical ID, time and role. Only stage;
    one film cannot automatically activate an ambiguous spelling change."""
    check_rows(before);check_rows(after)
    pack=read_pack(root)
    pending={ (r["old"].casefold(),r["new"].casefold()):r for r in pack.get("pending",[]) }
    edited={(r.get("id"),r["start"],r["end"],r["speaker"]):r for r in after if r.get("id") is not None}
    seen=set()
    known={(r.get("old","").casefold(),r.get("new","").casefold()) for r in pack["rules"]+pack.get("custom",[]) if r.get("old")}
    for x in before:
        if x.get("id") is None:continue
        y=edited.get((x.get("id"),x["start"],x["end"],x["speaker"]))
        if not y or x["text"]==y["text"] or risk(x["text"],y["text"]):continue
        a,b=TOKEN.findall(x["text"]),TOKEN.findall(y["text"])
        for tag,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if tag!="replace" or not (1<=j-i<=4 and 1<=l-k<=4):continue
            old,new=" ".join(a[i:j])," ".join(b[k:l])
            if not re.fullmatch(r"[^\W_]+(?: [^\W_]+)*",old) or not re.fullmatch(r"[^\W_]+(?: [^\W_]+)*",new):continue
            if old.casefold()==new.casefold() or SequenceMatcher(None,old.casefold(),new.casefold()).ratio()<.6:continue
            key=(old.casefold(),new.casefold())
            if key in known:continue
            entry=pending.setdefault(key,dict(id="U-"+digest(key)[:12],old=old,new=new,action="REVIEW",sources=[],count=0))
            evidence=digest([source,x["id"],x["start"],x["text"],y["text"]])
            if evidence in entry.get("evidence",[]):continue
            entry.setdefault("evidence",[]).append(evidence)
            entry["count"]+=1
            if source not in entry["sources"]:entry["sources"].append(source)
            seen.add(key)
    if seen:
        pack["pending"]=list(pending.values())
        save_pack(pack,root)
    return len(seen)


def approve_candidate(rid,root=ROOT,automatic=False):
    pack=read_pack(root)
    chosen=next((r for r in pack.get("pending",[]) if r["id"]==rid),None)
    if chosen is None:raise ValueError("Không tìm thấy quy tắc chờ duyệt.")
    existing=[r for r in pack["rules"]+pack.get("custom",[]) if (r.get("old") or "").casefold()==chosen["old"].casefold()]
    if any(r.get("new","").casefold()!=chosen["new"].casefold() for r in existing):
        raise ValueError("Quy tắc xung đột • Giữ trong danh sách chờ.")
    if automatic and (len(chosen.get("sources",[]))<2 or match_protected(chosen["old"],PROTECTED_DEFAULT+tuple(pack.get("protected",[]))) or risk(chosen["old"],chosen["new"])):
        raise ValueError("Cần bằng chứng từ hai dự án và không xung đột từ bảo vệ. Có thể lưu để rà soát.")
    chosen=dict(chosen,action="AUTO_FIX" if automatic else "REVIEW",approved=bool(automatic))
    pack.setdefault("custom",[]).append(chosen)
    pack["pending"]=[r for r in pack["pending"] if r["id"]!=rid]
    save_pack(pack,root)


def guard_ai(rows, groups, cfg):
    """AI can correct wording; it cannot delete, join, shift or silently alter
    protected details in the automatic cleaner. Uncertain text stays for review."""
    if len(rows)!=len(groups):
        raise ValueError("AI trả sai số dòng • Giữ transcript trước khi kiểm tra.")
    out=[]
    for old,(_,new) in zip(rows,groups):
        if cfg.get("review315"):
            from .context315 import dense, uncertain_phrase
            if dense(old["text"]) or uncertain_phrase(old["text"]):
                out.append(([old],old))
                continue
        if (not new or not normalize(new["text"]) or new.get("uncertain") or
                risk(old["text"],new["text"]) or
                (new["text"]!=old["text"] and match_protected(old["text"],cfg["protect"])) or
                SequenceMatcher(None,old["text"].casefold(),new["text"].casefold(),autojunk=False).ratio()<.67):
            out.append(([old],dict(old,cleaning_ai_flag="AI • Đề xuất không đủ an toàn, giữ câu gốc")))
        else:
            out.append(([old],dict(old,text=new["text"])))
    return out


def read_learning_transcript(path):
    """Strict comparison parser: never silently renumber IDs or infer times."""
    from .subtitle_manager import seconds
    from .subtitle_processor import cue
    source=Path(path).read_text("utf-8-sig").strip()
    rows=[]
    for block in re.split(r"\n[ \t]*\n",source):
        lines=block.splitlines()
        if len(lines)<3 or not lines[0].strip().isdigit() or lines[1].count("-->")!=1:
            raise ValueError("Transcript cần ID, timeline và lời thoại; xuất TXT/SRT từ app.")
        a,b=map(seconds,lines[1].split("-->"))
        text="\n".join(lines[2:])
        role=re.match(r"^\[Vai ([ABC])\][ \t]*",text)
        r=cue(a,b,text[role.end():] if role else text,speaker=role[1] if role else "A")
        r["id"]=int(lines[0])
        rows.append(r)
    check_rows(rows)
    return rows


def frame_filter(cfg, backend, merge, noise, job, home, capture=None):
    """Build one pre-verification pass. Existing jobs keep their original order."""
    from .precision import DEEP, EN_DEEP
    if not cfg or not cfg.get("preverify316") or backend not in (DEEP, EN_DEEP):
        return None
    english = backend == EN_DEEP
    active = (dict(cfg, mode="safe", pack=dict(cfg["pack"], rules=[], custom=[]))
              if english else cfg)

    def prepare(rows):
        # Missing lines must reach the frame reader, even when they look like noise.
        decisions = analyze(rows, active, merge=merge, noise=noise, job=job, continuous_ocr=True)
        kept = []
        for d in decisions:
            group = d["group"]
            if any(r.get("incomplete") for r in group):
                for row in group:
                    kept.append(dict(group=[row], best=row, apply=False, codes=[],
                                     flags=["OCR • Có thể thiếu dòng"], suggestion=""))
                continue
            if (english and noise and active["mode"] == "safe" and cfg["mode"] != "safe"
                    and not d.get("review315") and len(group) == 1
                    and not any(group[0].get(k) for k in ("anchor", "bo_locked"))
                    and not match_protected(group[0]["text"], cfg["protect"])
                    and re.fullmatch(r"(?i)(?:https?://|www\.)\S+", group[0]["text"].strip())):
                d.update(best=None, apply=True, codes=["OCR • URL"])
            kept.append(d)
        job.check()
        report(home, "ocr" if capture is None else "before-ai", kept, cfg)
        if capture is not None:
            capture.extend(kept)
        return [row.copy() for row in result(kept)]

    return prepare
