from .base_tts import Speech
from xml.sax.saxutils import escape
import re

AZURE = ["vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"]


class Azure(Speech):
    def __init__(self, secret):
        import azure.cognitiveservices.speech as speech

        if not secret.get("key") or not re.fullmatch(
            "[a-z][a-z0-9]{2,30}", secret["region"]
        ):
            raise ValueError("Kiểm tra khóa và mã vùng Azure, ví dụ eastus.")
        self.sdk = speech
        self.cfg = speech.SpeechConfig(
            subscription=secret["key"], region=secret["region"]
        )
        self.cfg.set_speech_synthesis_output_format(
            speech.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm
        )

    def speak(self, text, settings, path):
        name = settings["voice"]
        if name not in AZURE+["en-US-JennyNeural","en-US-GuyNeural","en-US-AriaNeural"]:
            raise ValueError("Tên giọng Azure không hợp lệ.")
        rate = (settings["rate"] - 1) * 100
        pitch = settings["pitch"]
        xml = f"""<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{name[:5]}"><voice name="{name}"><prosody rate="{rate:+.1f}%" pitch="{pitch:+.1f}st">{escape(text)}</prosody></voice></speak>"""
        synth = self.sdk.SpeechSynthesizer(speech_config=self.cfg, audio_config=None)
        result = synth.speak_ssml_async(xml).get()
        if result.reason != self.sdk.ResultReason.SynthesizingAudioCompleted:
            raise RuntimeError(
                "Azure từ chối yêu cầu. Kiểm tra khóa, vùng, mạng và hạn mức."
            )
        path.write_bytes(result.audio_data)
