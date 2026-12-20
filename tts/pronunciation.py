import re
from core.subtitle_processor import clean


def prepare(text, overrides):
    s = clean(text)
    for line in overrides.splitlines():
        if not line.strip():
            continue
        key, sep, val = line.partition("=")
        if not sep or not key.strip() or not val.strip():
            raise ValueError("Từ điển cần dạng AI=ây ai")
        s = re.sub(
            r"(?<!\w)" + re.escape(key.strip()) + r"(?!\w)", lambda _: val.strip(), s
        )
    return s
