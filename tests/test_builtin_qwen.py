from core import builtin_qwen as q
from core.video_reader import Job, Cancelled
import hashlib, pytest


@pytest.fixture
def model(monkeypatch, tmp_path):
    data = b"GGUFtest-model"
    path = tmp_path / "Thư mục" / "model.gguf"
    path.parent.mkdir()
    monkeypatch.setattr(q, "MODEL", path)
    monkeypatch.setattr(q, "SIZE", len(data))
    monkeypatch.setattr(q, "SHA", hashlib.sha256(data).hexdigest())
    return data, path


def test_resume(model, monkeypatch):
    data, path = model
    path.with_suffix(".part").write_bytes(data[:4])

    class Response:
        status_code = 206
        headers = {"Content-Range": "bytes 4-13/14"}

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def raise_for_status(self):
            assert True

        def iter_content(self, size):
            yield data[4:]

    def get(url, **kwargs):
        assert kwargs["headers"]["Range"] == "bytes=4-"
        return Response()

    monkeypatch.setattr(q.requests, "get", get)
    q.install(Job())
    assert path.read_bytes() == data
    monkeypatch.setattr(
        q.requests, "get", lambda *a, **k: pytest.fail("unexpected update")
    )
    q.install(Job())
    q.check(Job())


def test_verify(model):
    data, path = model
    path.write_bytes(b"bad!" + data[4:])
    with pytest.raises(ValueError):
        q.check(Job())
    path.write_bytes(data)
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        q.check(j)


def test_bad_partial(model):
    data, path = model
    part = path.with_suffix(".part")
    part.write_bytes(bytes(len(data)))
    with pytest.raises(ValueError):
        q.install(Job())
    assert not path.exists() and not part.exists()
