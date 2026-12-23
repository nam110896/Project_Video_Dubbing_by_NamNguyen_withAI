from config.settings import ROOT, VOICE
import json, asyncio, time
from functools import lru_cache
from pathlib import Path
import soundfile as sf

VIE = "VieNeu-TTS"
EDGE = "Edge TTS"
SAMPLE = "Chào bạn đã sử dụng app này nhé."


@lru_cache(maxsize=2)
def _presets(path, stamp):
    """The preset file is over 2 MB and is consulted for every spoken line."""
    names = list(json.loads(Path(path).read_text("utf8"))["presets"])
    return tuple(sorted(names, key=lambda x: x != "Minh Quân"))


def voices(kind):
    if kind == VIE:
        p = ROOT / "vieneu/assets/voices_v3_nano.json"
        if not p.is_file():
            return []
        return list(_presets(str(p), p.stat().st_mtime_ns))
    if kind == EDGE:
        return ["vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"]
    return [VOICE] if kind == "Piper" else []


class Nano:
    def __init__(self, threads=4):
        from vieneu.v3nano import V3NanoVieNeuTTS

        self.tts = V3NanoVieNeuTTS(onnx_dir=str(ROOT / "models/nano"), threads=threads)

    def speak(self, text, settings, path):
        voice = settings["voice"]
        if voice not in voices(VIE):
            raise ValueError("Chọn lại giọng VieNeu.")
        if not any(c.isalnum() for c in text):
            import numpy as np
            sf.write(str(path), np.zeros(3600,dtype=np.float32), 24000)
            return
        steps = settings.get("nano_steps", 16)
        audio = self.tts.infer(text, voice=voice, speed=settings["rate"], steps=steps, sway=-1.0 if steps == 8 else 0.0)
        if not len(audio):
            raise ValueError("Không tạo được âm thanh.")
        sf.write(str(path), audio, self.tts.sample_rate)


class EdgeError(ValueError):
    def __init__(self, message, *, retry=False, isolated=False):
        super().__init__(message)
        self.retry, self.isolated = retry, isolated


def edge_error(exc):
    import aiohttp
    from edge_tts import exceptions as e
    if isinstance(exc, (aiohttp.ClientConnectorCertificateError, aiohttp.ClientSSLError)):
        return EdgeError("Lỗi chứng chỉ TLS. Kiểm tra ngày giờ Windows và chứng chỉ hệ thống.")
    if isinstance(exc, aiohttp.ClientResponseError):
        code = exc.status
        if code in (401, 403, 429):
            return EdgeError(f"Dịch vụ Edge TTS HTTP {code}: quyền hoặc giới hạn yêu cầu. Hãy thử lại sau.")
        return EdgeError(f"Dịch vụ Edge TTS HTTP {code}.", retry=500 <= code < 600)
    if isinstance(exc, e.NoAudioReceived):
        return EdgeError("Edge TTS không trả âm thanh cho câu này.", retry=True, isolated=True)
    if isinstance(exc, (TimeoutError, aiohttp.ClientConnectionError, e.ConnectionClosedBeforeAudio, e.IncompleteAudio, e.WebSocketError)):
        return EdgeError("Kết nối bị gián đoạn hoặc hết thời gian chờ.", retry=True)
    return EdgeError("Không tạo được âm thanh (" + type(exc).__name__ + ").")


class Edge:
    def __init__(self, job):
        self.job = job
        self.retries = 0
        self.next_request = 0.0

    def wait(self, seconds):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            self.job.check()
            time.sleep(min(.1, max(0, deadline-time.monotonic())))
        self.job.check()

    def speak(self, text, settings, path):
        import edge_tts
        from edge_tts.network import SSL_CTX
        from core.video_reader import Cancelled
        if not getattr(self, "certs_loaded", False):
            SSL_CTX.load_default_certs()

        voice = settings["voice"]
        if voice not in voices(EDGE) and voice not in ("en-US-JennyNeural","en-US-GuyNeural"):
            raise EdgeError("Chọn Nam Minh hoặc Hoài My.")
        if not any(c.isalnum() for c in text):
            # Dấu câu thuần túy là khoảng nghỉ, không yêu cầu dịch vụ đọc.
            import numpy as np
            sf.write(str(path), np.zeros(3600, dtype=np.float32), 24000)
            return
        temp = path.with_suffix(".mp3")

        async def save():
            task = asyncio.create_task(
                edge_tts.Communicate(
                    text, voice,
                    rate=f"{round((settings['rate'] - 1) * 100):+d}%",
                    connect_timeout=8, receive_timeout=30,
                ).save(str(temp))
            )
            try:
                while not task.done():
                    self.job.check()
                    await asyncio.wait([task], timeout=0.2)
                await task
            finally:
                if not task.done():
                    task.cancel()
                    await asyncio.gather(task, return_exceptions=True)

        for attempt in range(3):
            self.wait(max(0, self.next_request-time.monotonic()))
            self.next_request = time.monotonic() + 0.8
            try:
                asyncio.run(save())
                if not temp.is_file() or not temp.stat().st_size:
                    raise edge_tts.exceptions.NoAudioReceived("Empty response")
                self.job.run(["-i", temp, "-ar", 24000, "-ac", 1, path])
                return
            except Cancelled:
                raise
            except Exception as exc:
                err = edge_error(exc)
                if not err.retry or attempt == 2:
                    raise err from None
                self.retries += 1
            finally:
                temp.unlink(missing_ok=True)
            self.wait(2 ** (attempt + 1))
