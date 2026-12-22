import cv2, numpy as np
from config.settings import model, MODELS, providers
from .subtitle_processor import clean
from .multiline34 import layout


FOREIGN = {
    "Trung giản thể": "chi_sim",
    "Trung phồn thể": "chi_tra",
    "Nhật": "jpn",
    "Hàn": "kor",
    "Anh": "eng",
    "Anh • Đa khung": "eng",
}


def crop(img, roi):
    h, w = img.shape[:2]
    x, y, r, b = roi
    return img[round(y * h) : round(b * h), round(x * w) : round(r * w)]


def variants(img):
    yield img
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.createCLAHE(2, (8, 8)).apply(cv2.medianBlur(gray, 3))
    yield cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    yield cv2.cvtColor(
        cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8)),
        cv2.COLOR_GRAY2BGR,
    )


def session(name):
    import onnxruntime as ort

    opts = ort.SessionOptions()
    from .performance18 import current
    opts.intra_op_num_threads = min(3,current()["threads"])
    opts.inter_op_num_threads = 1
    return ort.InferenceSession(
        str(model(name)), sess_options=opts, providers=providers()
    )


class OCR:
    def __init__(self, backend="PaddleOCR"):
        self.foreign_cache = {}
        self.lang = FOREIGN.get(backend)
        self.chinese = FOREIGN.get(backend) in ("chi_sim", "chi_tra")
        self.tess = None
        self.detail = None
        from .adaptive import AUTO

        from .precision import DEEP

        self.deep = backend == DEEP
        self.adaptive = backend == AUTO or self.deep
        if backend == "Việt HD" or self.adaptive:
            import tesserocr
            from .viet_read import VietReader

            model("vie_best.traineddata")
            self.detail = VietReader(
                tesserocr.PyTessBaseAPI(
                    path=str(MODELS), lang="vie_best", psm=tesserocr.PSM.SINGLE_LINE
                )
            )
        self.last = None
        self.incomplete = False
        self.line_cache = {}
        if backend == "Tesseract" or backend in FOREIGN:
            import tesserocr

            lang = FOREIGN.get(backend, "vie")
            model(lang + ".traineddata")
            self.tess = tesserocr.PyTessBaseAPI(
                path=str(MODELS),
                lang=lang,
                psm=tesserocr.PSM.SINGLE_LINE
                if self.chinese
                else tesserocr.PSM.SINGLE_BLOCK,
            )
        else:
            self.vietnamese = OCR("Tesseract")
            self.det = session("PP-OCRv5_mobile_det.onnx")
            self.rec = session("latin_PP-OCRv5_mobile_rec.onnx")
            self.chars = (
                [""] + model("latin.txt").read_text("utf8").splitlines() + [" "]
            )
            if len(self.chars) != self.rec.get_outputs()[0].shape[-1]:
                raise ValueError("Sai bảng ký tự OCR.")

    def boxes(self, img):
        h, w = img.shape[:2]
        scale = min(1280 / w, 960 / h, 2)
        W, H = [max(32, round(x * scale / 32) * 32) for x in (w, h)]
        x = cv2.resize(img, (W, H)).astype("float32") / 255
        x = (x - np.float32([0.485, 0.456, 0.406])) / np.float32([0.229, 0.224, 0.225])
        p = self.det.run(None, {"x": x.transpose(2, 0, 1)[None]})[0][0, 0]
        contours, _ = cv2.findContours(
            (p > 0.28).astype("uint8"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        boxes = []
        for c in contours:
            a, b, u, v = cv2.boundingRect(c)
            if v < 4 or u < v or p[b : b + v, a : a + u].mean() < 0.34:
                continue
            boxes.append((a * w / W, b * h / H, (a + u) * w / W, (b + v) * h / H))
        lines = []
        for x, y, r, b in sorted(boxes, key=lambda a: a[1]):
            if lines and y < lines[-1][3] - 0.3 * (b - y):
                l = lines[-1]
                lines[-1] = (min(l[0], x), min(y, l[1]), max(r, l[2]), max(b, l[3]))
            else:
                lines.append((x, y, r, b))
        return [
            (
                max(0, int(x - (b - y) * 0.65)),
                max(0, int(y - (b - y) * 0.56)),
                min(w, int(r + (b - y) * 0.65)),
                min(h, int(b + (b - y) * 0.56)),
            )
            for x, y, r, b in lines
        ]

    def recognize(self, img):
        if self.tess:
            a = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            self.tess.SetImageBytes(a.tobytes(), a.shape[1], a.shape[0], 1, a.shape[1])
            return clean(self.tess.GetUTF8Text()), self.tess.MeanTextConf() / 100
        width = max(12, min(1600, round(img.shape[1] * 48 / img.shape[0])))
        x = np.zeros((1, 3, 48, max(320, width)), np.float32)
        x[0, :, :, :width] = (
            cv2.resize(img, (width, 48)).transpose(2, 0, 1).astype("float32") / 127.5
            - 1
        )
        p = self.rec.run(None, {"x": x})[0][0]
        ids = p.argmax(1)
        idx = np.where((ids != 0) & (ids != np.r_[-1, ids[:-1]]))[0]
        return clean("".join(self.chars[ids[i]] for i in idx)), float(
            p[idx, ids[idx]].mean()
        ) if idx.size else 0

    def read(self, img, roi, threshold=0.8):
        if img is None:
            return "", 0.0, 0.0
        part = crop(img, roi)
        if min(part.shape[:2]) < 6:
            raise ValueError("Vùng phụ đề quá nhỏ.")
        import hashlib

        key = hashlib.blake2b(part.tobytes(), digest_size=16).digest()
        if self.last and self.last[0] == key:
            return self.last[1]
        self.incomplete=False
        if self.lang:
            from .foreign35 import read_lines
            multi=read_lines(self,part,threshold)
            if multi:
                self.last=(key,multi)
                return multi
        if self.chinese:
            from .chinese import StableReader

            if not hasattr(self, "zh_reader"):
                self.zh_reader = StableReader(self.tess)
            result = self.zh_reader.read(part)
        else:
            result = self.lines(part, threshold)
        self.last = (key, result)
        return result

    def lines(self, part, threshold):
        boxes = (
            [(0, 0, part.shape[1], part.shape[0])] if self.tess else self.boxes(part)
        )
        isolated = {}
        if self.detail:
            from .viet_read import outlined

            if self.deep:
                isolated = dict(outlined(part,3))
                boxes = layout(part,boxes,isolated)
            else:
                isolated = dict(outlined(part)) if boxes else {}
                if self.detail.repeat(part, isolated) and self.last and self.last[1][0]:
                    return self.last[1]
                boxes = list(isolated) or boxes
        self.incomplete = False
        fresh = {}
        found = []
        for x, y, r, b in sorted(
            sorted(boxes, key=lambda l: l[2] - l[0], reverse=True)[:3 if self.deep else 2],
            key=lambda l: l[1],
        ):
            key = None
            if self.deep:
                import hashlib
                key = ((x,y,r,b),threshold,hashlib.blake2b(part[y:b,x:r].tobytes(),digest_size=16).digest())
                if key in self.line_cache:
                    fresh[key] = self.line_cache[key]
                    found.append(fresh[key])
                    continue
            best = ("", 0.0)
            if self.detail:
                best = self.detail.line(part, (x, y, r, b))
                if self.adaptive and (not isolated or best[1] < 0.75):
                    from .adaptive import flexible
                    from .proof import language

                    alt = flexible(self.detail, part[y:b, x:r])
                    if alt[1] + 0.35 * language(alt[0]) > best[1] + 0.35 * language(
                        best[0]
                    ):
                        best = alt
                if self.deep:
                    from .precision import refine

                    best = refine(
                        self.detail,
                        part,
                        (x, y, r, b),
                        isolated.get((x, y, r, b)),
                        best,
                        threshold,
                    )
                if best[1] >= 0.62:
                    found.append((*best, (y + b) / 2 / part.shape[0]))
                    if key and best[1]>=threshold:
                        fresh[key] = found[-1]
                    continue
            for v in variants(part[y:b, x:r]):
                txt, score = (self if self.tess else self.vietnamese).recognize(v)
                if not self.tess and score < threshold:
                    from difflib import SequenceMatcher

                    latin, second = self.recognize(v)
                    # Latin PP-OCRv5 cannot represent every Vietnamese vowel.
                    # Never substitute its answer for a credible Vietnamese reading.
                    if not txt or score < 0.25:
                        txt, score = latin, min(second, 0.60)
                    elif SequenceMatcher(None, txt, latin).ratio() > 0.95:
                        score = min(0.79, max(score, second * 0.76))
                if any(c.isalnum() for c in txt) and score > best[1]:
                    best = txt, score
                if best[1] >= threshold:
                    break
            if self.detail and best[1] < 0.62:
                raw = cv2.cvtColor(part[y:b, x:r], cv2.COLOR_BGR2GRAY)
                txt, c = self.detail.recognize(255 - raw)
                if c > best[1] and any(ch.isalnum() for ch in txt):
                    best = (txt, c)
            if self.deep and len(boxes)>1 and best[1]<.5:
                # Retry just the weak band with more margins and contrast.
                from .adaptive import flexible
                patch = part[y:b,max(0,x-8):r+8]
                retry = flexible(self.detail,cv2.copyMakeBorder(patch,6,6,4,4,cv2.BORDER_REPLICATE))
                if retry[1]>best[1]:
                    best = retry
            if best[1] > 0.18:
                found.append((*best, (y + b) / 2 / part.shape[0]))
        if self.deep:
            self.line_cache = fresh
            self.incomplete = len(found)<len(boxes)
        if not found:
            return "", 0.0, 0.0
        return (
            " ".join(x[0] for x in found),
            min(.45, threshold * .8) if self.incomplete else min(x[1] for x in found),
            sum(x[2] for x in found) / len(found),
        )
