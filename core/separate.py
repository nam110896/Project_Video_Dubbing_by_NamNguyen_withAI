"""Local, bounded-window MDX instrumental inference for Inst HQ 3."""

import numpy as np, soundfile as sf
from .ocr_engine import session
from config.settings import DATA, providers
import hashlib, onnxruntime as ort
from pathlib import Path

MODEL = DATA / "Inst_HQ_3.onnx"
SHA = "317554b07fe1ea5279a77f2b1520a41ea4b93432560c4ffd08792c30fddf9adc"


def check_mdx(p):
    with Path(p).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Cần đúng mô hình UVR-MDX-NET-Inst_HQ_3.onnx.")


def isolate(inp, dest, job):
    if not MODEL.is_file():
        raise ValueError("Hãy nhập mô hình tách nền Inst HQ 3 trong tab Trộn âm.")
    check_mdx(MODEL)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    net = ort.InferenceSession(str(MODEL), sess_options=opts, providers=providers())
    n, hop = 6144, 1024
    length = 255 * hop
    margin = 8192
    step = length - 2 * margin
    window = np.hanning(n + 1)[:-1].astype("float32")
    with (
        sf.SoundFile(str(inp)) as src,
        sf.SoundFile(str(dest), "w", 44100, 2, subtype="FLOAT", format="RF64" if len(src)*8>=2**32-4096 else "WAV") as out,
    ):
        for pos in range(0, len(src), step):
            job.check()
            start = max(0, pos - margin)
            src.seek(start)
            buf = np.zeros((2, length), np.float32)
            off = max(0, margin - pos)
            x = src.read(length - off, dtype="float32").T
            buf[:, off : off + x.shape[1]] = x
            frames = np.lib.stride_tricks.sliding_window_view(
                np.pad(buf, ((0, 0), (n // 2, n // 2)), mode="reflect"), n, axis=1
            )[:, ::hop]
            z = np.fft.rfft(frames * window, axis=2)[:, :, :-1].transpose(0, 2, 1)
            X = (
                np.stack([z.real, z.imag], axis=1)
                .reshape(1, 4, n // 2, 256)
                .astype("float32")
            )
            X[:, :, :3] = 0
            y = net.run(None, {net.get_inputs()[0].name: X})[0][0]
            back = (
                np.fft.irfft((y[::2] + 1j * y[1::2]).transpose(0, 2, 1), n=n, axis=2)
                * window
            )
            wav = np.zeros((2, length + n), np.float32)
            weight = np.zeros(length + n, np.float32)
            for i in range(256):
                a = i * hop
                wav[:, a : a + n] += back[:, i]
                weight[a : a + n] += window**2
            a = n // 2 + margin
            b = a + min(step, len(src) - pos)
            out.write((wav[:, a:b] / weight[a:b]).T)
            job.report(0.25 + 0.35 * min(1, (pos + step) / len(src)), "Tách nền • MDX")
