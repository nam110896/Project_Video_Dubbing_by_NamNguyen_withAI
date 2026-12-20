from tts.tts_cache import plan
from config.settings import verify


def test_local_cache(work, voices, rows, config):
    verify()
    assert plan(rows, config, work / "cache")[1]["chars"] == 0
    tasks, q = plan(rows * 2, dict(config, backend="Azure", price=12), work / "cache")
    assert q["requests"] == len(rows)
    assert q["chars"] == q["cached"]


def test_blank_credentials():
    from tts.azure_tts import Azure
    from tts.google_tts import Google
    import importlib.util, pytest

    if importlib.util.find_spec("azure") is None:
        pytest.skip("Optional cloud SDK unavailable")
    with pytest.raises(ValueError):
        Azure({})
    with pytest.raises(ValueError):
        Google({})
