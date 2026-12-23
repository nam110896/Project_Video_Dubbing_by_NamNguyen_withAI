"""Review-only gates, enabled by new snapshots. No model or project writes."""
import re

AMBIGUOUS = re.compile(r"(?i)(?<!\w)(?:con gói|em gói|bà nãy|bạn nãy|phụ thôn)(?!\w)")
DENSE = "OCR-DENSE • Nhiều mã rời và ký hiệu, đối chiếu khung hình"
CONTEXT = "OCR-CONTEXT • Cụm đa nghĩa, giữ nguyên để duyệt"


def uncertain_phrase(text):
    folded = text.casefold()
    for m in AMBIGUOUS.finditer(folded):
        term = m[0]
        before, after = folded[:m.start()], folded[m.end():]
        if term.endswith(" gói"):
            if re.search(r"\b(?:người|cô|đứa|nàng) $", before) and not re.match(
                    r"\s+(?:quà|bánh|hàng|đồ|lại|cho|giúp|ghém|thuốc)\b", after):
                continue
            if re.match(r"\s+(?:ruột|của|duy nhất|mang bầu)\b", after):
                continue
        if term.endswith(" nãy") and re.match(r"\s*,\s*(?:có vẻ|tôi|mình|ngài|hắn)\b", after):
            continue
        if term == "phụ thôn" and (re.search(r"\b(?:trông chờ vào|gặp|thưa|bẩm) $",before)
                                    or re.match(r"\s+(?:đã|đỡ|ra lệnh|của)\b",after)):
            continue
        return True
    return False


def dense(text):
    # Count independent tokens rather than a single long invoice/date/URL.
    if len(text)<18 or re.search(r'(?i)https?://|www\.|bit\.ly/',text):
        return False
    parts = text.split()
    digit_parts = sum(any(c.isdigit() for c in word) for word in parts)
    if len(parts)<6 or digit_parts<4:
        return False
    mixed = sum(any(c.isalpha() for c in word) and any(c.isdigit() for c in word)
                for word in parts)
    normal = sum(len(word)>=3 for word in re.findall(r"[^\W\d_]+", text))
    weird = sum(not c.isalnum() and not c.isspace() and c not in '.,:;!?/–-%' for c in text)
    return (digit_parts * 3 >= len(parts) and ((normal * 4 <= len(parts) and weird >= 1) or (mixed >= 4 and weird >= 5))
            and (mixed>=3 or (mixed>=1 and weird>=1 and digit_parts>=4)))
