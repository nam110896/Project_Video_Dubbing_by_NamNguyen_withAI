from .base_tts import Speech
from config.settings import VOICE, model, providers
import wave


class Local(Speech):
    def __init__(self):
        from piper import PiperVoice

        model(VOICE + ".onnx.json")
        self.voice = PiperVoice.load(
            str(model(VOICE + ".onnx")), use_cuda="CUDAExecutionProvider" in providers()
        )

    def speak(self, text, settings, path):
        from piper.config import SynthesisConfig

        opts = SynthesisConfig(
            length_scale=1 / settings["rate"], noise_scale=0.5, noise_w_scale=0.333
        )
        with wave.open(str(path), "wb") as f:
            self.voice.synthesize_wav(text, f, syn_config=opts)
