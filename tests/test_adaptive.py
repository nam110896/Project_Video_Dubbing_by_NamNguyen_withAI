from core.adaptive import AUTO, analyze, extract
from core.video_reader import Job, probe
from core.ocr_engine import OCR
from PIL import Image, ImageFont, ImageDraw
import numpy as np, cv2, pytest, os


@pytest.mark.parametrize(
    "size,pos,bg,fg",
    [
        ((540, 960), 0.28, "white", "black"),
        ((960, 540), 0.5, "#101133", "cyan"),
        ((960, 540), 0.12, "black", "yellow"),
    ],
)
def test_position(work, size, pos, bg, fg):
    w, h = size
    f = ImageFont.truetype("arial.ttf" if os.name == "nt" else "DejaVuSans.ttf", 34)
    im = Image.new("RGB", size, bg)
    ImageDraw.Draw(im).text(
        (w // 2, int(h * pos)), "Xin chào Việt Nam!", anchor="mm", font=f, fill=fg
    )
    img = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    engine = OCR(AUTO)
    p = work / f"v{pos}.png"
    im.save(p)
    dst = p.with_suffix(".mov")
    j = Job()
    j.run(
        [
            "-loop",
            "1",
            "-i",
            p,
            "-t",
            "2",
            "-r",
            "10",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            dst,
        ]
    )
    info = analyze(probe(dst, j), j)
    assert info is not None
    roi = info[0]
    text = engine.read(img, roi)[0]
    print(size, fg, roi, text)
    assert roi[1] < pos < roi[3] and "Việt Nam" in text


def test_embedded(clip, work):
    j = Job()
    p = work / "Phụ đề tiếng Việt.srt"
    p.write_text(
        "1\n00:00:00,500 --> 00:00:01,700\n<i>Xin chào bạn!</i>\n\n", encoding="utf8"
    )
    out = work / "Thử phụ đề.mkv"
    j.run(
        [
            "-i",
            clip["path"],
            "-i",
            p,
            "-map",
            "0:v:0",
            "-map",
            "1:0",
            "-c",
            "copy",
            "-metadata:s:s:0",
            "language=vie",
            out,
        ]
    )
    v = probe(out, j)
    assert v["tracks"][0]["language"] == "vie"
    r = extract(v, v["tracks"][0]["index"], j)
    assert r[0]["text"] == "Xin chào bạn!" and r[0]["start"] == 0.5
