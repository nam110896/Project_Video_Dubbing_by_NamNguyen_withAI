import pytest, os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PIL import Image, ImageDraw, ImageFont
from core.video_reader import Job, probe
from core.subtitle_detector import scan
from tts.voice_manager import generate
from tts.tts_cache import plan
from config.settings import VOICE


@pytest.fixture(scope="session")
def work(tmp_path_factory):
    return tmp_path_factory.mktemp("Phụ đề")


@pytest.fixture(scope="session")
def clip(work):
    font = ImageFont.truetype("arial.ttf" if os.name == "nt" else "DejaVuSans.ttf", 39)
    for k, text in enumerate(["Xin chào Việt Nam!", "Hẹn gặp lại bạn."]):
        img = Image.new("RGB", (960, 540), "#193053")
        d = ImageDraw.Draw(img)
        d.text(
            (480, 446),
            text,
            anchor="mm",
            font=font,
            stroke_width=2,
            stroke_fill="black",
            fill="white" if k == 0 else "yellow",
        )
        img.save(work / f"{k}.png")
    p = work / "Thử video.mp4"
    j = Job()
    j.run(
        [
            "-f",
            "lavfi",
            "-i",
            "color=c=0x193053:s=960x540:d=8:r=10",
            "-i",
            work / "0.png",
            "-i",
            work / "1.png",
            "-filter_complex",
            "[0][1]overlay=enable='gte(t,1)*lt(t,4)'[v];[v][2]overlay=enable='gte(t,4.5)*lt(t,7.5)'",
            "-c:v",
            "libx264",
            "-threads",
            2,
            p,
        ]
    )
    return probe(p, j)


@pytest.fixture(scope="session")
def rows(clip, work):
    return scan(clip, (0, 0.75, 1, 1), "PaddleOCR", 5, 0.8, Job(), folder=work)


@pytest.fixture(scope="session")
def config():
    return dict(backend="Piper", dict="", voices={"A": VOICE}, rate=1, pitch=0, price=0)


@pytest.fixture(scope="session")
def voices(rows, config, work):
    tasks, q = plan(rows, config, work / "cache")
    return generate(tasks, {}, Job(), dict(cached=0, generated=0, failed=0), q["chars"])


@pytest.fixture
def opt():
    return dict(
        mode=1,
        voice=1,
        original=0.2,
        music=0.8,
        dialog=0.1,
        low=0.85,
        high=1.2,
        normalize=True,
        fade=0.05,
        quality=0,
    )
