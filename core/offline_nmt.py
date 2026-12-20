"""Local CPU inference with CTranslate2 and pretrained Argos/OPUS-MT models."""
import os
from collections import OrderedDict
from config.settings import MODELS

NAME = "NMT • dịch nhanh offline (miễn phí)"
PAIRS = {"Trung giản thể": "zh_en", "Trung phồn thể": "zt_en",
         "Nhật": "ja_en", "Hàn": "ko_en", "Anh": "en_vi"}
ROOT = MODELS / "offline_translation"
# Keep at most two small models warm across jobs.
_cache = OrderedDict()


def pair_path(pair):
    p = ROOT / pair
    if not (p / "model" / "model.bin").is_file() or not (p / "sentencepiece.model").is_file():
        raise ValueError(f"Thiếu model NMT {pair}. Cài lại bản update chứa model.")
    return p


def model(pair, job):
    job.check()
    if pair in _cache:
        _cache.move_to_end(pair)
        return _cache[pair]
    job.report(0, f"NMT • Nạp {pair} trên CPU")
    p = pair_path(pair)
    try:
        import ctranslate2 as ct
        import sentencepiece as sp
        from .performance18 import current
        policy=current()
        if len(_cache) >= 2:
            _cache.popitem(last=False)
        obj = (sp.SentencePieceProcessor(model_file=str(p / "sentencepiece.model")),
               ct.Translator(str(p / "model"), device="cpu", compute_type="int8",
                             intra_threads=policy["threads"], inter_threads=1))
    except (ImportError, OSError, RuntimeError, AttributeError, ValueError) as e:
        raise ValueError(f"Không nạp được NMT {pair}: {type(e).__name__}. Kiểm tra bản cài/CPU.") from e
    job.check()
    _cache[pair] = obj
    return obj


def step(texts, pair, job):
    tok, tr = model(pair, job)
    tokens = [tok.encode(s, out_type=str) for s in texts]
    if any(not t or len(t)>384 for t in tokens):
        raise ValueError("NMT: câu quá dài hoặc trống. Chia nội dung thành các câu trước khi dịch.")
    job.check()
    results = tr.translate_batch(tokens, beam_size=3, max_input_length=0,
                                 max_decoding_length=512, return_end_token=True)
    job.check()
    values = []
    for r in results:
        h = r.hypotheses[0]
        if not h or h[-1] != "</s>":
            raise ValueError("NMT chưa hoàn tất một câu; hãy chia câu dài hoặc thử model khác.")
        values.append(" ".join(tok.decode(h[:-1]).replace("▁", " ").split()))
    if len(values) != len(texts) or any(not v or "⁇" in v or "-->" in v for v in values):
        raise ValueError("NMT trả bản dịch thiếu hoặc chứa ký tự không nhận dạng.")
    return values


def translate_texts(texts, lang, job):
    if lang == "Việt":
        return list(texts)
    if lang not in PAIRS:
        raise ValueError("NMT offline: chọn rõ ngôn ngữ nguồn (Trung, Nhật, Hàn hoặc Anh).")
    pair = PAIRS[lang]
    pair_path(pair)
    pair_path("en_vi")
    if pair != "en_vi":
        texts = step(texts, pair, job)
    return step(texts, "en_vi", job)


def run(rows, pending, cfg, job, save):
    from .performance18 import current,guard
    size = min(4 if current()["mode"]=="Low Memory" else 16, max(1, cfg["batch"]))
    count = len(pending)
    for a in range(0, count, size):
        group = pending[a:a+size]
        guard(job,a/count)
        job.check()
        job.report(a/count, f"NMT • {a}/{count} câu")
        try:
            result = translate_texts([rows[i]["text"] for i in group], cfg["language"], job)
        except ValueError:
            save({rows[i]["id"]: ("", -1) for i in group})
            raise
        save({rows[i]["id"]: (s, 0) for i,s in zip(group,result,strict=True)})
        job.report((a+len(group))/count, f"NMT • {a+len(group)}/{count} câu")
    return 0
