"""Installer for the US English Piper voice, shared by books and video."""
import hashlib
import json
import tempfile
from pathlib import Path
from urllib.request import urlopen

MODEL = 'en_US-lessac-medium.onnx'
FILES = (MODEL, MODEL+'.json')
BASE = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/'
SHA256 = '5efe09e69902187827af646e1a6e9d269dee769f9877d17b16b1b46eeaaf019f'


class Cancelled(Exception):
    pass


def probe(path):
    from piper import PiperVoice
    engine = PiperVoice.load(str(path), use_cuda=False)
    if not any(chunk.audio_int16_bytes for chunk in engine.synthesize("Hello.")):
        raise ValueError("Piper • No audio")


def install(folder, progress, cancelled, source=None):
    def check():
        if cancelled():
            raise Cancelled()
    folder = Path(folder)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        for i, name in enumerate(FILES):
            check()
            digest = hashlib.sha256()
            count = 0
            stream = (Path(source)/name).open('rb') if source else urlopen(BASE+name, timeout=20)
            with stream as inp, (stage/name).open('wb') as out:
                if not source and not inp.geturl().startswith('https://'):
                    raise ValueError('HTTPS')
                while True:
                    check()
                    data = inp.read(256*1024)
                    if not data:
                        break
                    count += len(data)
                    if count > (1024**2 if i else 70*1024**2):
                        raise ValueError(name)
                    digest.update(data)
                    out.write(data)
                    progress(96 if i else min(95, count*95//63200000))
            if not i and digest.hexdigest()!=SHA256:
                raise ValueError('SHA-256 • '+name)
        cfg = json.loads((stage/FILES[1]).read_text(encoding='utf-8'))
        if cfg['audio']['sample_rate']!=22050 or cfg['espeak']['voice']!='en-us' or not cfg['phoneme_id_map']:
            raise ValueError(FILES[1])
        check()
        progress(98)
        probe(stage/MODEL)
        check()
        saved, added = [], []
        try:
            for name in FILES:
                target = folder/name
                if target.exists():
                    backup = stage/(name+'.old')
                    target.replace(backup)
                    saved.append((backup,target))
            for name in reversed(FILES):
                target = folder/name
                (stage/name).replace(target)
                added.append(target)
        except Exception:
            for target in added:
                target.unlink(missing_ok=True)
            for backup,target in saved:
                backup.replace(target)
            raise
