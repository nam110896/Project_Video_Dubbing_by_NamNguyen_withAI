import os, pytest
from pathlib import Path
from core import builtin_qwen as q, lab
from core.video_reader import Job, Cancelled
from core.subtitle_manager import stamp


@pytest.mark.skipif(not os.getenv("LIVE_GGUF"), reason="needs GGUF and llama-server")
def test_long_repeated(tmp_path):
    q.EXE = Path(os.environ["LIVE_EXE"]).resolve()
    q.MODEL = Path(os.environ["LIVE_GGUF"]).resolve()
    phrases = [
        "Good morning.",
        "Where are you going?",
        "To the station.",
        "I will drive you.",
        "Thank you.",
    ]
    doc = lab.Document(
        "".join(
            f"{i + 1}\n{stamp(i)} --> {stamp(i + 1)}\n[Vai A] {phrases[i % 5]}\n\n"
            for i in range(12005)
        )
    )
    cfg = dict(language="Anh", context=8192, batch=5, prompt="")
    saved = lambda: lab.fetch(tmp_path, doc.key, q.NAME + "#" + lab.digest(cfg))
    j = Job(lambda f, msg: j.cancel() if f > 0 else None)
    try:
        with pytest.raises(Cancelled):
            lab.run(tmp_path, doc, q.NAME, cfg, j)
        assert len(saved()) == 5
        assert lab.run(tmp_path, doc, q.NAME, cfg, Job()) == 0
        values = {n: x for n, (x, s) in saved().items()}
        assert len(values) == 12005
        out = lab.Document(doc.render(values))
        for a, b in zip(out.rows, doc.rows, strict=True):
            assert all(a[k] == b[k] for k in ("id", "start", "end", "speaker"))
        print(list(values.items())[:5], len(values))
    finally:
        q.release()
