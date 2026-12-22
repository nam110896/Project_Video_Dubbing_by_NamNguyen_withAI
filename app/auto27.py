"""Auto Process uses the selected configuration without silently substituting models."""
from core.ocr_engine import FOREIGN


def require_model(model, job, ai, q, inv):
    if model not in ai.MODELS:
        raise ValueError(f"Model '{model}' không hỗ trợ Auto Process. Chọn Qwen3 cục bộ trong Cài đặt.")
    if model == q.NAME:
        if not q.ready():
            raise ValueError(f"Chưa cài {model}. Chọn Cài AI hoặc chọn model khác trong Cài đặt.")
    else:
        inv.storage.ensure(job)
        if model not in (inv.tags() or {}):
            raise ValueError(f"Chưa có model {model} trên Ollama. Cài model hoặc chọn lại trong Cài đặt.")


def workflow_steps(m):
    from core.ocr_engine import FOREIGN
    steps=dict(m.options.state())
    route=getattr(m,"route301","")
    if route in ("full301","review301"):
        steps.update(ai=True,render=route=="full301")
        if m.ocr.engine.currentText() in FOREIGN:
            steps["polish"]=True
    return steps


def describe(m, delivery=None, steps=None):
    o = m.ocr
    engine = o.engine.currentText()
    if steps is None: steps = workflow_steps(m)
    selected = m.deep_model.currentText()
    model = o.language_translator.currentText() if engine in FOREIGN else selected if steps["ai"] else "Tắt AI"
    if steps["polish"]:
        model += " + " + selected + " (Việt → Việt)"
    start, end = o.intro.text() or "0", o.outro.text() or "0"
    filters = " • ".join((f"Gộp OCR: {'Bật' if o.merge.isChecked() else 'Tắt'}",
                          f"Lọc rác: {'Bật' if o.noise.isChecked() else 'Tắt'}",
                          f"Thanh lọc trước/sau: {'Bật' if steps['first'] else 'Tắt'}/{'Bật' if steps['second'] else 'Tắt'}"))
    roi = tuple(m.player.view.roi)
    if not getattr(m,"restarting",None) and [w.value() for w in m.options.rect] != getattr(m.options, "initial", []):
        roi = tuple(x.value()/100 for x in m.options.rect)
    region = " / ".join(f"{x*100:.1f}%" for x in roi)
    if not steps["render"]:
        output = "Dừng tại Biên tập"
    else:
        quick = m.output.mp4_mode.currentIndex() == 1
        mix = (f"Nhanh • âm gốc {m.output.quick_original_pct.value()}%, giọng Việt 100%"
               if quick else "Bình thường • " + ", ".join(f"{title} {m.mixer.percent[k].value()}%" for k,title in (("original","Gốc"),("voice","Giọng Việt"),("dialog","Hội thoại"),("music","Nhạc"))))
        output = f"{m.studio.backend.currentText()} / {m.studio.voices['A'].currentText()} • {m.studio.rate.value():.2f}× • {mix}"
    return (f"OCR: {engine} • {o.rate_label()} • tin cậy {o.conf.value():.2f}\n"
            f"Vùng chữ (trái/trên/phải/dưới): {region}\n"
            f"Bỏ đầu/cuối: {start} / {end} • AI: {model}\n{filters}\n{output}")


def install(m):
    from .widgets import label
    # Current settings are visible before launching instead of opening a modal
    # dialog on every automatic run.
    w = label("")
    w.setStyleSheet("color: #99d8cf")
    m.ocr.box.insertWidget(m.ocr.box.count()-3, w)
    m.ocr.auto_config = w
    def refresh(*_):
        w.setText(describe(m))
    for widget, signal in [
        (m.ocr.engine, "currentTextChanged"), (m.ocr.fps, "currentTextChanged"),
        (m.ocr.merge, "toggled"), (m.ocr.noise, "toggled"),
        *[(x,"valueChanged") for x in m.options.rect],
        *[(x,"valueChanged") for x in m.mixer.percent.values()],
        (m.ocr.language_translator, "currentTextChanged"), (m.ocr.conf, "valueChanged"),
        (m.ocr.intro, "textChanged"), (m.ocr.outro, "textChanged"), (m.deep_model, "currentTextChanged"),
        (m.studio.backend, "currentTextChanged"), (m.studio.voices["A"], "currentTextChanged"),
        (m.studio.rate, "valueChanged"), (m.output.mp4_mode, "currentIndexChanged"),
        (m.output.quick_original_pct, "valueChanged"),
        *[(x, "toggled") for x in m.options.checks.values()],
    ]:
        getattr(widget, signal).connect(refresh)
    m.player.view.changed.connect(refresh)
    refresh()
