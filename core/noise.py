"""Remove web watermarks without discarding neighboring dialogue."""

import re, unicodedata
from .subtitle_processor import clean

URL = re.compile(r"""(?ix)
(?<!\w)(?:
(?:https?\s*:\s*/\s*/|www\s*\.\s*)[^\s<>"'“”]+
|(?:[\w-]+\.)+(?:com|net|org|vn|tv|io|co|me|info|xyz|app|gg|ly|be|edu|us|jp|kr|cn|club|site|online)\b(?:\s*/\s*[^\s<>"'“”]*)?
)""")
# A shortener and the following slug often split into several OCR tokens.
SHORT = re.compile(r"""(?ix)(?<!\w)['’]?
(?:(?:b[iíìịï1l!|]?[t†i!l1]?|it|off)\s*[.·,]\s*[ilt1|]y|btlly|bịfy|[ilj]v|ly|m(?=/anim))
\s*[/⁄] \s*[:'’]*\s* [^\s]+""")
PREFIX = re.compile(
    r"(?i)(?<!\w)b[iíịï1l][t†!]\s*\.\s*[li1]y(?:7\w+|\s+[“”]\w+)?(?!\w)"
)
SLUG = re.compile(r"(?i)(?<!\w)[\w†!¡]{0,12}vi[eê]?[t†f]su[b8][\w†]{0,4}(?!\w)")


def flat(t):
    t = unicodedata.normalize("NFD", t.casefold().replace("†", "t").replace("đ", "d"))
    return "".join(c for c in t if c.isalnum())


def noise(t):
    f = flat(t)
    if not f:
        return True
    if re.fullmatch(r"(?:[a-z0-9]{0,5}sub[t1][vy]?|[ao]n[i1]mev[i1]?)", f):
        return True
    if re.fullmatch(
        r"(?i)(?:[bcdfghjklmnpqrstvwxzñ]['.!]*|[bcdfghjklmnpqrstvwxz]\s+[ìí]|mm(?:\s+li)?[ .]*|[bcdfghjklmnpqrstvwxz]{2,4}[=.!]+|°\s*là)",
        t,
    ):
        return True
    if re.fullmatch(r"\d+[#!%=]+", t) and not t.endswith(("!", "%")):
        return True
    if t.isnumeric():
        return False
    if len(t) <= 24:
        digits = sum(c.isdigit() for c in t)
        odd = sum(
            not c.isalnum() and not c.isspace() and c not in ".,?!…’'-:()%\"“”"
            for c in t
        )
        letters = re.findall(r"[^\W\d_]+", t)
        if digits >= 2 and odd and re.search("[ÿñ¿`]", t):
            return True
        if digits and odd and not any(len(w) >= 3 for w in letters):
            return True
        if digits and odd >= 2 and (re.search(r"[ÿñ¿`]", t) or digits >= 3):
            return True
        if re.fullmatch(
            r"(?i)(?:[a-z]\s*[-| ]+|[a-z]?\d+[a-z]+\s*%|\d+[a-z]\s+\d+)", t
        ):
            return True
        if re.fullmatch("[a-z]{14,}", t) and re.search(
            "[bcdfghjklmnpqrstvwxyz]{4,}", t
        ):
            return True
        if odd >= 3 and not any(len(w) >= 4 for w in letters):
            return True
    return False


def strip_noise(text, vi=True):
    from .transcript_cleanup import symbol_noise

    if symbol_noise(text):
        return ""
    t = clean(text)
    # Handle a split watermark ending in a damaged "vietsubtv" suffix.
    t = re.sub(
        r"(?i)(?<!\w)bi[†t]\.\s*[il]y\s*/\s*(?:[\w¡†]{1,12}\s+){1,2}(?:[\w†]{0,8}sub[†t1][vy]|b†v)\.?",
        " ",
        t,
    )
    t = SHORT.sub(" ", t)
    t = URL.sub(" ", t)
    t = PREFIX.sub(" ", t)
    t = SLUG.sub(" ", t)
    t = clean(t)
    if t != clean(text):
        t = t.strip(" |—•")
        if vi and re.fullmatch(
            r"(?i)(?:[bcdfghjklmnpqrstvwxz][)]?|\d+[=\d-]*|[a-z]\d\s+[a-zđ]{2,5})", t
        ):
            return ""
    return "" if not t or (vi and noise(t)) else t


def proposals(rows, vi=True):
    groups = []
    for r in rows:
        t = strip_noise(r["text"], vi)
        best = None if not t else r if r["text"] == t else dict(r, text=t)
        groups.append(([r], best))
    return groups
