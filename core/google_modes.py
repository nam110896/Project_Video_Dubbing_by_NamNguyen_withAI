"""Two independent Vietnamese translation providers. Never switch on failure."""

from html.parser import HTMLParser
import time
import requests
from .translate import LANG, google

FREE = "Google Web • miễn phí"
CLOUD = "Google Cloud API"
MODES = (FREE, CLOUD)


class Result(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.level = 0
        self.count = 0

    def handle_starttag(self, tag, attrs):
        if tag == "div":
            if self.level:
                self.level += 1
            elif {"result-container", "t0"}.intersection(
                (dict(attrs).get("class") or "").split()
            ):
                self.level = 1
                self.count += 1
        if self.level and tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.level and tag == "div":
            self.level -= 1

    def handle_data(self, data):
        if self.level:
            self.parts.append(data)


def parse_web(page):
    parser = Result()
    parser.feed(page)
    parser.close()
    text = "".join(parser.parts).strip()
    if not text or parser.level or parser.count != 1:
        raise ValueError("Google Web không trả về bản dịch rõ ràng. Thử lại sau.")
    return text


def parse_json(payload):
    # GTX returns a list of sentence fragments, not the Cloud API schema.
    try:
        parts = payload[0]
        if not isinstance(parts, list) or not parts:
            raise ValueError
        if any(not isinstance(p, list) or not p or not isinstance(p[0], str) for p in parts):
            raise ValueError
        text = "".join(p[0] for p in parts).strip()
        if not text or "-->" in text:
            raise ValueError
        return text
    except (TypeError, IndexError, KeyError, ValueError):
        raise ValueError("Google miễn phí không trả JSON dịch hợp lệ.") from None


def web(session, text, code):
    try:
        r = session.get(
            "https://translate.googleapis.com/translate_a/single",
            params={"client": "gtx", "sl": code or "auto", "tl": "vi", "dt": "t", "q": text},
            timeout=(6, 20),
            allow_redirects=False,
        )
    except requests.RequestException:
        raise ValueError("Không kết nối được Google miễn phí. Kiểm tra mạng rồi thử lại.") from None
    if r.status_code != 200:
        raise ValueError(f"Google miễn phí HTTP {r.status_code}: dịch vụ có thể giới hạn hoặc yêu cầu xác minh. Hãy thử lại sau hoặc chọn NMT offline miễn phí.")
    try:
        return parse_json(r.json())
    except requests.exceptions.JSONDecodeError:
        raise ValueError("Google miễn phí trả phản hồi không phải JSON. Thử NMT offline.") from None


def validate_key(key):
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise ValueError("Nhập khóa Google Cloud Translation API vào ô Google Cloud.")


def groups(rows, pending, limit):
    batch = []
    size = 0
    for i in pending:
        n = len(rows[i]["text"])
        if batch and (len(batch) >= limit or size + n > 4500):
            yield batch
            batch, size = [], 0
        batch.append(i)
        size += n
    if batch:
        yield batch


def run(rows, pending, model, cfg, job, key, save):
    if model not in MODES:
        raise ValueError("Nguồn Google không hợp lệ.")
    cloud = model == CLOUD
    if cloud:
        validate_key(key)
    code = LANG[cfg["language"]]
    done = 0
    cache = {}
    next_call = 0
    with requests.Session() as session:
        for batch in groups(rows, pending, min(100, cfg["batch"]) if cloud else 1):
            job.check()
            job.report(done / len(pending), f"{model} • {done}/{len(pending)}")
            texts = [rows[i]["text"] for i in batch]
            try:
                if any(not s.strip() or len(s) > 4500 for s in texts):
                    raise ValueError("Mỗi câu cần từ 1 đến 4.500 ký tự.")
                if cloud:
                    result = google(texts, code, key)
                else:
                    text = texts[0]
                    if text not in cache:
                        while time.monotonic() < next_call:
                            job.check()
                            time.sleep(0.08)
                        cache[text] = web(session, text, code)
                        next_call = time.monotonic() + 1
                    result = [cache[text]]
                if len(result) != len(batch) or any(not v.strip() for v in result):
                    raise ValueError("Thiếu kết quả dịch.")
            except ValueError as exc:
                save({rows[i]["id"]: ("", -1) for i in batch})
                raise ValueError(
                    f"{model} • Dòng {batch[0] + 1}. {exc} Đã lưu các câu xong. Dùng Translate All để tiếp tục."
                ) from None
            save({rows[i]["id"]: (v.strip(), 0) for i, v in zip(batch, result)})
            done += len(batch)
            job.report(done / len(pending), f"{model} • {done}/{len(pending)}")
    return 0
