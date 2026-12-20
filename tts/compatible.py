"""Optional local TTS server implementing the audio/speech protocol."""

import requests


class LoopbackSpeech:
    def __init__(self, job):
        self.job = job

    def speak(self, text, settings, path):
        self.job.check()
        with requests.Session() as client:
            client.trust_env = False
            with client.post(
                "http://127.0.0.1:8000/v1/audio/speech",
                json=dict(
                    model=settings["model"],
                    voice=settings["voice"],
                    input=text,
                    response_format="wav",
                    speed=settings["rate"],
                ),
                timeout=(3, 90),
                allow_redirects=False,
                stream=True,
            ) as res:
                if res.status_code != 200:
                    raise ValueError("Kiểm tra model và giọng máy chủ TTS nội bộ.")
                with path.open("wb") as stream:
                    for chunk in res.iter_content(65536):
                        self.job.check()
                        stream.write(chunk)
                        if stream.tell() > 64 * 1024 * 1024:
                            raise ValueError("Dữ liệu âm thanh quá lớn.")
