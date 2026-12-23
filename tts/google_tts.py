from .base_tts import Speech


class Google(Speech):
    def __init__(self, secret):
        from google.cloud import texttospeech as sdk

        self.sdk = sdk
        if not secret.get("google"):
            raise ValueError("Chọn tệp JSON tài khoản dịch vụ Google.")
        try:
            self.client = sdk.TextToSpeechClient.from_service_account_file(
                secret["google"]
            )
        except Exception:
            raise ValueError("Không đọc được thông tin xác thực Google.") from None

    def voices(self,locale="vi-VN"):
        try:
            return {
                v.name: v.ssml_gender.name
                for v in self.client.list_voices(
                    request={"language_code": locale}, timeout=25, retry=None
                ).voices
                if locale in v.language_codes
            }
        except Exception:
            raise ValueError(
                "Không tải được giọng Google. Kiểm tra quyền API và kết nối."
            ) from None

    def speak(self, text, settings, path):
        s = self.sdk
        result = self.client.synthesize_speech(
            input=s.SynthesisInput(text=text),
            voice=s.VoiceSelectionParams(language_code=settings["voice"][:5], name=settings["voice"]),
            audio_config=s.AudioConfig(
                audio_encoding=s.AudioEncoding.LINEAR16,
                speaking_rate=settings["rate"],
                pitch=settings["pitch"],
            ),
            timeout=40,
            retry=None,
        )
        path.write_bytes(result.audio_content)
