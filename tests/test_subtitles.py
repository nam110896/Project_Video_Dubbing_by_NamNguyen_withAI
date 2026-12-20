import pytest, json
from core.subtitle_manager import *
from core.subtitle_processor import clean


def test_unicode(work):
    import unicodedata

    original = "Nguyễn Huệ, Trường Sa và Đắk Lắk!"
    assert clean(unicodedata.normalize("NFD", original)) == original
    r = cue(0, 3, original, 0.41)
    with pytest.raises(ValueError):
        validate([r], 5, 0.8)
    r["status"] = "approved"
    validate([r], 5, 0.8)
    save(work / "project.json", [r])
    assert (
        json.loads((work / "project.json").read_text("utf8"))["rows"][0]["original"]
        == original
    )
    assert seconds(stamp(7200.035)) == 7200.035
