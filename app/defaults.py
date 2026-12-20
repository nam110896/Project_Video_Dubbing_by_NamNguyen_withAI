"""Portable preferences. Never serialize projects, credentials or video paths."""

import json
from pathlib import Path
from config.settings import DATA
from core.subtitle_manager import atomic
from core.watermark import checked
from core.local_review import MODELS
from .ai_manager import settings
from .widgets import QFileDialog

DEFAULT = DATA / "Cau_hinh_mac_dinh.txt"


def capture(m):
    o = m.ocr
    view = m.player.view
    return dict(
        version=1,
        roi=list(view.roi),
        confirmed=view.confirmed,
        masks=[list(r) for r in view.masks],
        ocr=o.engine.currentText(),
        fps=o.fps.currentText(),
        threshold=o.conf.value(),
        merge=o.merge.isChecked(),
        noise=o.noise.isChecked(),
        after_scan=o.auto_review.currentText(),
        model=settings().value("Preferred", "", type=str),
        review_mode=settings().value("ReviewMode", 0, type=int),
        batch=m.editor.batch.currentText(),
        vietcheck=m.editor.vietcheck.isChecked(),
        mix=m.mixer.cfg(),
    )


def validate(m, d):
    def between(v, a, b):
        return type(v) in (int, float) and a <= v <= b

    def check(ok):
        if not ok:
            raise ValueError(
                "Cấu hình TXT không hợp lệ. Hãy kiểm tra lại các vùng, OCR, AI và trộn âm."
            )

    check(isinstance(d, dict) and d.keys() == capture(m).keys() and d["version"] == 1)
    check(isinstance(d["roi"], list) and isinstance(d["masks"], list))
    checked([d["roi"]])
    checked(d["masks"])
    check(
        all(
            isinstance(r, list) and all(between(v, 0, 1) for v in r)
            for r in [d["roi"]] + d["masks"]
        )
    )
    check(d["roi"] != [0, 0, 1, 1])
    o = m.ocr
    for key, widget in [
        ("ocr", o.engine),
        ("fps", o.fps),
        ("after_scan", o.auto_review),
        ("batch", m.editor.batch),
    ]:
        check(isinstance(d[key], str) and widget.findText(d[key]) >= 0)
    check(between(d["threshold"], o.conf.minimum(), o.conf.maximum()))
    check(
        d["model"] in ("", *MODELS)
        and type(d["review_mode"]) == int
        and d["review_mode"] in (0, 1)
    )
    check(all(type(d[k]) == bool for k in ("confirmed", "noise", "merge", "vietcheck")))
    c = d["mix"]
    check(
        isinstance(c, dict)
        and c.keys() == m.mixer.cfg().keys()
        and c["mix_version"] == 2
    )
    check(
        type(c["mode"]) == int
        and c["mode"] in (0, 1, 2, 3, 4)
        and type(c["normalize"]) == bool
    )
    check(
        between(c["fade"], 0, 10) and all(between(c[k], 0, 2) for k in m.mixer.levels)
    )
    return d


def store(m, path=None):
    d = validate(m, capture(m))
    atomic(path or DEFAULT, json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    m.status.setText("Đã lưu cấu hình • " + str(path or DEFAULT))


def restore(m, path=None, imported=False):
    f = Path(path or DEFAULT)
    if not imported and not f.exists():
        return
    try:
        d = validate(m, json.loads(f.read_text("utf-8-sig")))
    except (OSError, ValueError, TypeError, OverflowError) as e:
        m.alert(ValueError("Không đọc được cấu hình. " + str(e)))
        return
    if imported:
        atomic(DEFAULT, json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    o = m.ocr
    apply(m, d)


def apply(m, d):
    o = m.ocr
    o.engine.setCurrentText(d["ocr"])
    o.fps.setCurrentText(d["fps"])
    o.remember_rate()
    o.auto_review.setCurrentText(d["after_scan"])
    o.conf.setValue(d["threshold"])
    o.merge.setChecked(d["merge"])
    o.noise.setChecked(d["noise"])
    m.editor.batch.setCurrentText(d["batch"])
    m.editor.vietcheck.setChecked(d["vietcheck"])
    settings().setValue("Preferred", d["model"])
    settings().setValue("ReviewMode", d["review_mode"])
    m.mixer.restore(d["mix"])
    view = m.player.view
    view.masks = checked(d["masks"])
    if m.video is not None:
        m.video["masks"] = view.masks
    m.importer.set_roi(tuple(d["roi"]), d["confirmed"])
    m.status.setText(
        "Đã áp dụng cấu hình • Kiểm tra vùng xanh và vùng cam trước khi quét."
    )


def export_file(m):
    path = QFileDialog.getSaveFileName(
        m, "Sao chép cấu hình", DEFAULT.name, "TXT (*.txt)"
    )[0]
    if path:
        store(m, path)


def import_file(m):
    path = QFileDialog.getOpenFileName(m, "Nhập cấu hình", "", "TXT (*.txt)")[0]
    if path and m.ask("Dùng cấu hình này cho video hiện tại và các video mới?"):
        restore(m, path, True)
