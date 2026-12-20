from core.subtitle_timing import *


def test_timing(rows):
    for row, begin, end in zip(rows, [1, 4.5], [4, 7.5], strict=True):
        assert abs(row["start"] - begin) < 0.15 and abs(row["end"] - end) < 0.15
    sentence = ("Chào bạn!", 0.9, 0.5)
    assert same(sentence, sentence)
    assert not same(sentence, ("", 0, 0))
