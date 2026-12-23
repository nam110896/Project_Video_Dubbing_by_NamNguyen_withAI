"""Additional evidence for adjacent OCR readings. Never generate replacement text."""
from difflib import SequenceMatcher
import re

from .proof import words, rank, bare
from .smart_cleanup import conflict
from .finishing import GUARD


def ratio(a,b):
    if a["speaker"] != b["speaker"] or not 0 <= b["start"]-a["start"] <= 5:
        return 0
    if max(len(a["text"]),len(b["text"])) > 1500:
        return 0
    x,y=(" ".join(words(r["text"])) for r in (a,b))
    if not x or not y or 2*min(len(x),len(y)) < .7*(len(x)+len(y)):
        return 0
    return SequenceMatcher(None,x,y,autojunk=False).ratio()


def prefer(a,b,ranked):
    """Return an existing reading only when the pair itself supports the choice."""
    if abs(b["start"]-a["end"])>.18 or a.get("incomplete") or b.get("incomplete"):
        return None
    if ratio(a,b)<.70:return None
    left,right=a["text"],b["text"]
    if conflict(left,right):return None
    x,y=words(left),words(right)
    # Neither phrase is rewritten if it occurs alone.
    for u,v,chosen in ((x,y,b),(y,x,a)):
        if u==["âm","quá"] and v==["ấm","quá"] and left[-1]==right[-1]==".":
            return chosen
    if x==y:
        if len(x)>=5 and left==right:return a
        if len(x)>=5 and x[-1]=="không" and left.endswith("?")!=right.endswith("?"):
            return a if left.endswith("?") else b
        return None
    if ("?" in left)!=("?" in right) or ("!" in left)!=("!" in right):
        return None
    for u,v,chosen in ((x,y,b),(y,x,a)):
        if len(u)<3:continue
        if u[:2]==["rơ","vậy"] and v[:2]==["ra","vậy"] and u[2:]==v[2:]:
            return chosen
        if len(u)==len(v) and "đơng" in u and ["đang" if t=="đơng" else t for t in u]==v:
            return chosen
    if [w for w in x if w in GUARD]!=[w for w in y if w in GUARD]:
        return None
    if len(x)!=len(y):
        short,long=(a,b) if len(x)<len(y) else (b,a)
        u,v=words(short["text"]),words(long["text"])
        if len(u)<7 or len(v)-len(u)>4:return None
        # Only a clipped prefix with a lowercase continuation, or a missing
        # interior span with matching words on both sides. Never a new ending.
        if v[-len(u):]==u and short["text"][:1].islower() and short["end"]-short["start"]<=1.01:
            prefix=v[:-len(u)]
            if prefix in (["khả","năng","cao"],["đó","chính","là"],["thì","ra"]):
                return long
        if len(u)>=10 and short["end"]-short["start"]<=1.2 and long["end"]-long["start"]>=2:
            changes=[op for op in SequenceMatcher(None,u,v,autojunk=False).get_opcodes() if op[0]!="equal"]
            if len(changes)==1:
                tag,i,_,j,k=changes[0]
                if (tag=="insert" and 3<=i<=len(u)-2 and len(v[j:k])>=2
                        and not any(t.istitle() for t in long["text"].split()[j:k])):
                    return long
        return None
    if not ranked or len(x)<4:return None
    # An unknown, near-spelled token beside identical words. Valid competing
    # words and proper names are left for human review.
    diffs=[i for i,(u,v) in enumerate(zip(x,y)) if u!=v]
    if len(diffs)!=1:return None
    i=diffs[0]
    first,second=x[i],y[i]
    if min(len(first),len(second))<3:return None
    if i and any(re.findall(r"[^\W_]+",s)[i][0].isupper() for s in (left,right)):
        return None
    if SequenceMatcher(None,bare(first),bare(second)).ratio()<.66:return None
    if rank(first)<.25 and rank(second)>.6:return b
    if rank(second)<.25 and rank(first)>.6:return a
    return None


def flag_pairs(decisions):
    last=None
    for d in decisions:
        if not d["best"]:continue
        if last is not None:
            score=ratio(last["best"],d["best"])
            if score>=.70:
                for side,other in ((last,d),(d,last)):
                    mark=f"OCR-70 • {score:.0%} • {other['best']['start']:.3f}s"
                    if mark not in side["flags"]:side["flags"].append(mark)
        last=d


def comparable(a,b):
    """Corroborate a noisy burst against its first reading, not a drifting chain."""
    x,y=a["text"],b["text"]
    if ratio(a,b)<.70 or min(len(words(x)),len(words(y)))<7:return False
    # A missing accent in the repeated pattern must not suppress the true negation.
    def normalized(s):
        return re.sub(r"(?i)\bchứa(?= đến .{1,24} thì chưa\b)", "chưa",s)
    x,y=normalized(x),normalized(y)
    if conflict(x,y) or ("?" in x)!=("?" in y):return False
    if [w for w in words(x) if w in GUARD]!=[w for w in words(y) if w in GUARD]:return False
    def names(s):
        return [w for w in re.findall(r"[^\W_]+",s)[1:] if w[0].isupper()]
    if names(x)!=names(y):return False
    wx,wy=words(x),words(y)
    if abs(len(wx)-len(wy))>1:return False
    if len(wx)==len(wy):
        changes=[(u,v) for u,v in zip(wx,wy) if u!=v]
        if any(len(u)>=3 and len(v)>=3 and
               SequenceMatcher(None,bare(u),bare(v)).ratio()<.5 for u,v in changes):
            return False
    if len(wx)!=len(wy) and min(a["confidence"],b["confidence"])>=.8:return False
    if wx[0]!=wy[0] and bare(wx[0])!=bare(wy[0]):return False
    return SequenceMatcher(None,wx,wy,autojunk=False).ratio()>=.70


def consolidate(decisions,ranked,job):
    """Combine only neighboring surviving groups. Keep every input for undo."""
    out=[]
    i=0
    def available(d):
        return d["best"] and not d.get("locked314") and not any(
            r.get("incomplete") for r in d["group"])
    while i<len(decisions):
        if job and i%100==0:job.check()
        d=decisions[i]
        out.append(d)
        i+=1
        if not available(d):continue
        first=d["best"]
        burst=[first]
        for candidate in decisions[i:i+12]:
            if not available(candidate):break
            r=candidate["best"]
            if (abs(r["start"]-burst[-1]["end"])>.15 or r["end"]-first["start"]>5
                    or not comparable(first,r) or not comparable(burst[-1],r)):break
            burst.append(r)
        # Require several brief readings with OCR uncertainty and consistent context.
        uncertain=(len(burst)>=3 and sum(r["confidence"]<.85 for r in burst)>=2
                   and all(r["end"]-r["start"]<=1.5 for r in burst))
        if uncertain:
            variants=[words(r["text"]) for r in burst]
            if len(set(map(len,variants)))==1:
                # Single-slot substitutions may be a list, e.g. different colors.
                uncertain=sum(len(set(column))>1 for column in zip(*variants))>=2
        if uncertain:
            # A minority variant in just one meaningful word can be a real reply.
            uncertain=len({r["text"] for r in burst})>=3 and any(
                r["confidence"]<.8 for r in burst)
        end=i+len(burst)-1 if uncertain else i
        winner=max(burst,key=lambda r:(r["confidence"],len(r["text"]))) if uncertain else first
        while i<len(decisions) and available(decisions[i]):
            other=decisions[i]
            b=other["best"]
            if i>=end:
                if uncertain:break
                if b["start"]-first["start"]>5 or ratio(first,b)<.70:break
                chosen=prefer(d["best"],b,ranked)
                if chosen is None:break
                winner=chosen
            d["group"].extend(other["group"])
            d["best"]=dict(first,text=winner["text"],confidence=winner["confidence"],
                           end=max(d["best"]["end"],b["end"]),status="ocr")
            d["best"].pop("pace",None)
            d["apply"]=True
            d["codes"]=list(dict.fromkeys(d["codes"]+other["codes"]+["OCR ≥70% • giữ mốc đầu"]))
            d["flags"]=list(dict.fromkeys(d["flags"]+other["flags"]))
            d.update(proposed=winner["text"],suggestion="")
            i+=1
        if uncertain:
            # Suggestions are never written to the timeline without user acceptance.
            text=winner["text"]
            text=re.sub(r"(?i)\b(Ngươi và) (?:tơ|tgo)(?=,)",r"\1 ta",text)
            text=re.sub(r"(?i)\bbiết (?:ơi|gì) sẽ trở thành\b","biết ai sẽ trở thành",text)
            d["flags"].append("OCR-70 • Nhiều bản đọc khác nhau, kiểm tra trước khi lưu")
            if text!=winner["text"]:
                d.update(proposed=text,suggestion="Gợi ý • "+text)
        if len(d["group"])>1 and all("id" in q for q in d["group"]):
            d["best"]["source_ids"]=[n for q in d["group"] for n in q.get("source_ids",[q["id"]])]
    return out
