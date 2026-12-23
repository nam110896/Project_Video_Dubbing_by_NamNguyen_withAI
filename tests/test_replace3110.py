"""Find, replace, filters and saving in the editor of 3.1.10 (offscreen Qt)."""
import json
import unicodedata

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QPushButton

from app import workspace
from app.editor35 import Replace, choose_limit, clear_filters, header_menu, pattern, reordered, sort_view
from core.subtitle_manager import read_srt, srt, transcript_txt
from core.subtitle_processor import cue
from core.transcript33 import load_rows
from test_process15 import open_film
from test_release33 import select

SOUP = "Hôm nay tôi ăn toup 123 ở nhà."


@pytest.fixture(scope="module")
def project(clip, tmp_path_factory):
    folder = tmp_path_factory.mktemp("editor")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(workspace, "DATA", folder / "app")
        app = QApplication.instance() or QApplication([])
        w = open_film(app, clip, folder)
        yield app, w
        w.close()


@pytest.fixture
def film(project):
    """One real project for the whole file; every test starts without filters or sorting."""
    app, w = project
    w.ask = lambda text: True
    clear_filters(w.editor)
    sort_view(w.editor, None)
    return app, w


def fill(e, *lines):
    rows = [dict(cue(i, i + 1, t, [.91, .21, .6][i % 3], "ABC"[i % 3]), id=7 + 5 * i) for i, t in enumerate(lines)]
    e.fill(rows)
    return e.rows()


def words(e):
    return [r["text"] for r in e.rows()]


def dialog(e, key, value=""):
    d = Replace(e)
    d.key.setText(key)
    d.value.setText(value)
    d.preview()
    return d


def saved(w):
    home = w.workspace.home
    return load_rows(home, json.loads((home / "project.json").read_text("utf8")))


def test_only_the_match_changes_and_survives_reopen(film, tmp_path):
    app, w = film
    e = w.editor
    before = fill(e, SOUP, "toup 123", "Câu khác.")
    before[0].update(source_ids=[7, 8], bo_locked=True, bo_mute=[])
    e.fill(before)
    before = e.rows()
    d = dialog(e, "toup 123", "soup cua")
    d.apply()
    after = e.rows()
    assert words(e) == ["Hôm nay tôi ăn soup cua ở nhà.", "soup cua", "Câu khác."]
    drop = lambda r: {k: v for k, v in r.items() if k not in ("text", "status")}
    assert list(map(drop, after)) == list(map(drop, before))
    assert [r["text"] for r in saved(w)] == words(e)
    assert [r["id"] for r in saved(w)] == [7, 12, 17]
    srt(tmp_path / "a.srt", after, sequential=True)
    transcript_txt(tmp_path / "a.txt", after)
    assert [r["text"] for r in read_srt(tmp_path / "a.srt")] == words(e)
    assert "soup cua ở nhà" in (tmp_path / "a.txt").read_text("utf8")
    d.undo()
    assert e.rows() == before and [r["text"] for r in saved(w)] == [r["text"] for r in before]


def test_hidden_edit_is_announced(film):
    app, w = film
    e = w.editor
    fill(e, SOUP, "Câu khác.", "toup 123")
    e.find.setText("toup")
    assert e.total317.text() == "2 / 3" and "toup" in e.filter_note.text()
    d = dialog(e, "toup 123", "soup cua")
    d.apply()
    assert e.total317.text() == "0 / 3" and len(e.rows()) == 3  # hidden, never lost
    assert "Đã sửa, 2 dòng đang bị ẩn bởi bộ lọc" == d.hidden_note.text() == e.edited_note.text()
    assert not d.show_edited.isHidden() and not e.edited_button.isHidden()
    assert e.find.text() == "toup"  # the filter goes only on request
    d.reveal()
    assert e.total317.text() == "3 / 3" and d.show_edited.isHidden() and e.edited_button.isHidden()
    assert not e.table.isRowHidden(0) and e.table.currentRow() == 0


def test_find_does_not_edit(film):
    app, w = film
    e = w.editor
    before = fill(e, "abc abc", "x", "abc")
    d = Replace(e)
    d.key.setText("abc")
    d.next()
    assert d.cursor317 == 0 and d.found.extraSelections()[0].cursor.selectedText() == "abc"
    d.previous()
    assert d.cursor317 == 2
    d.next()
    assert d.cursor317 == 0 and "3 vị trí • 2 dòng" not in words(e)
    assert e.rows() == before  # an empty replacement is allowed since 3.1.11, but Find never applies it
    d.reject()
    assert e.rows() == before


@pytest.mark.parametrize("value", ["", "   ", "\t"])
def test_blank_replacement_never_deletes(film, value):
    """Only the phrase goes. A row is deleted only when no words remain, and only after asking (3.1.12)."""
    app, w = film
    e = w.editor
    before = fill(e, SOUP, "toup 123", "toup 123!")
    asked = []
    w.ask = lambda text: asked.append(text) or False
    d = dialog(e, "toup 123", value)
    assert e.rows() == before  # finding alone changes nothing
    assert ("Chỉ bỏ cụm từ" if value == "" else "khoảng trắng") in d.note.text()
    assert "2 dòng hết chữ sẽ bị xóa" in d.note.text()
    assert d.t.item(0, 3).text() == "Hôm nay tôi ăn ở nhà."
    assert d.t.item(1, 3).text() == d.t.item(2, 3).text() == "(hết chữ, dòng sẽ bị xóa)"
    d.apply()
    d.apply_all()
    assert e.rows() == before and len(asked) == 2 and asked[0].startswith("2 dòng không còn chữ")
    # Unticked rows stay, and nothing needs asking when no row is lost.
    d.t.item(1, 0).setCheckState(Qt.Unchecked)
    d.t.item(2, 0).setCheckState(Qt.Unchecked)
    d.apply()
    assert len(asked) == 2 and words(e) == ["Hôm nay tôi ăn ở nhà.", "toup 123", "toup 123!"]
    d.undo()
    assert e.rows() == before
    w.ask = lambda text: True
    d.preview()
    d.apply()
    assert words(e) == ["Hôm nay tôi ăn ở nhà."] == [r["text"] for r in saved(w)]
    assert "Đã xóa 2 dòng hết chữ" in d.note.text() and e.rows()[0]["id"] == before[0]["id"]
    d.undo()
    assert e.rows() == before
    for key in ("", "  "):
        d.key.setText(key)
        d.preview()
        assert not d.results and d.note.text() == "Nhập từ cần tìm."


@pytest.mark.parametrize("line, key, space, empty", [
    ("Đi hầu hạ phi tần khác. ngoài Ngọc Diệp nương nương sao?", "Đi hầu hạ phi tần khác",
     "ngoài Ngọc Diệp nương nương sao?", "ngoài Ngọc Diệp nương nương sao?"),
    ("mưa-gió", "-", "mưa gió", "mưagió"),
    ("a - b - c", "-", "a b c", "a b c"),
    ("Ăn toup, rồi về.", "toup", "Ăn, rồi về.", "Ăn, rồi về."),
    ("Dạ. Đi đi. Vâng.", "Đi đi", "Dạ. Vâng.", "Dạ. Vâng."),
    ("Dạ, toup.", "toup", "Dạ.", "Dạ."),
    ("Vâng, toup, đi thôi!", "toup", "Vâng, đi thôi!", "Vâng, đi thôi!"),
    ("-...Đi đi", "-", "...Đi đi", "...Đi đi"),
    ("toup toup ngon toup", "toup", "ngon", "ngon"),
    ("“toup” ngon", "toup", "“ ” ngon", "“” ngon"),
    ("mệt_quá_rồi", "_", "mệt quá rồi", "mệtquárồi")])
def test_space_and_empty_replacements(film, line, key, space, empty):
    app, w = film
    e = w.editor
    for value, wanted in ((" ", space), ("", empty)):
        fill(e, line, "Câu khác.")
        d = dialog(e, key, value)
        d.apply_all()
        assert words(e) == [wanted, "Câu khác."] == [r["text"] for r in saved(w)]
        # One at a time reaches the same text and visits every match once.
        fill(e, line, "Câu khác.")
        d = dialog(e, key, value)
        d.next()
        for _ in range(line.count(key)):
            d.one()
        assert words(e) == [wanted, "Câu khác."]


def test_one_blank_replacement_keeps_a_line_that_would_be_empty(film):
    """It is kept unless the person agrees to delete it; then the search goes on from the next row."""
    app, w = film
    e = w.editor
    before = fill(e, "toup", "ăn toup")
    d = dialog(e, "toup", "")
    w.ask = lambda text: False
    d.next()
    d.one()
    assert e.rows() == before
    w.ask = lambda text: True
    d.one()
    assert words(e) == ["ăn toup"] and d.cursor317 == 0
    d.one()
    assert words(e) == ["ăn"]
    fill(e, "toup", "toup!")
    d = dialog(e, "toup", "")
    d.apply_all()  # never the whole transcript
    assert words(e) == ["toup", "toup!"] and "Mọi dòng sẽ hết chữ" in d.note.text()


def test_delete_phrase_is_separate_and_confirmed(film):
    """TXT rules without a right side: replacing ignores them, the separate button applies them."""
    app, w = film
    e = w.editor
    before = fill(e, SOUP, "toup 123", "Ăn toup 123.")
    d = dialog(e, "toup 123")
    assert d.erase.isHidden()
    d.listing.setPlainText("toup 123 =\nHôm nay = Hôm qua")
    d.batch.setChecked(True)
    assert not d.erase.isHidden()
    d.preview()
    asked = []
    w.ask = lambda text: asked.append(text) or False
    d.delete_phrase()
    assert e.rows() == before and "3 dòng" in asked[0]
    d.apply()
    assert words(e) == ["Hôm qua tôi ăn toup 123 ở nhà.", "toup 123", "Ăn toup 123."]
    w.ask = lambda text: True
    d.preview()
    d.delete_phrase()
    assert words(e) == ["Hôm qua tôi ăn ở nhà.", "Ăn."]
    d.undo()
    assert e.rows() == before


def test_replace_messages_in_english(film):
    from app.appearance28 import known
    app, w = film
    e = w.editor
    fill(e, SOUP, "toup 123", "Câu khác.")
    for value in ("", " "):
        text = known(dialog(e, "toup 123", value).note.text())
        assert "1 rows with no words left will be deleted." in text and "dòng" not in text and "Thay" not in text


def test_one_match_at_a_time(film):
    app, w = film
    e = w.editor
    fill(e, "toup 123 và toup 123", "toup 123")
    d = dialog(e, "toup 123", "toup 1234")
    d.one()  # nothing chosen yet: only shows the first match
    assert words(e)[0] == "toup 123 và toup 123"
    d.next()
    d.one()
    assert words(e) == ["toup 123 và toup 1234", "toup 123"]
    d.one()
    assert words(e) == ["toup 123 và toup 1234", "toup 1234"]
    assert not d.single.isEnabled()  # no endless loop although the new text contains the key
    d.undo()
    assert words(e) == ["toup 123 và toup 123", "toup 123"]


@pytest.mark.parametrize("key", ["a+b", "a.b", "[x]", "(x)", "a\\b", "\\1", "$", "a|b", "^", "x{2}"])
def test_symbols_are_literal(film, key):
    app, w = film
    e = w.editor
    fill(e, f"Đầu {key} cuối", "aab acb x xx a b")
    d = dialog(e, key, r"\g<0>\n$1")
    assert len(d.hits) == 1
    d.apply_all()
    assert words(e) == [r"Đầu \g<0>\n$1 cuối", "aab acb x xx a b"]


def test_vietnamese_case_and_whole_word():
    rx, sub = pattern({"thế": "vậy"}, True, True)
    for form in ("NFC", "NFD"):
        assert rx.sub(sub, unicodedata.normalize(form, "như thế nhé, Thế thếa")) == unicodedata.normalize(form, "như ") + "vậy" + unicodedata.normalize(form, " nhé, Thế thếa")
    rx, sub = pattern({"THẾ": "vậy"}, False, False)
    assert rx.sub(sub, "thế Thế") == "vậy vậy"
    rx, _ = pattern({"the": "x"}, False, False)
    assert not rx.search(unicodedata.normalize("NFD", "thế"))  # not half a letter


def test_scope_ticks_and_sorting(film):
    app, w = film
    e = w.editor
    fill(e, "abc 1", "abc 2", "abc 3", "abc 4")
    sort_view(e, 4)
    select(e, 1, 3)
    d = dialog(e, "abc", "xyz")
    assert d.scope.currentIndex() == 2 and len(d.results) == 2
    d.t.item(0, 0).setCheckState(Qt.Unchecked)
    d.apply()
    assert words(e) == ["abc 1", "abc 2", "abc 3", "xyz 4"] and reordered(e)
    d.scope.setCurrentIndex(0)
    d.preview()
    d.t.item(0, 0).setCheckState(Qt.Unchecked)
    w.ask = lambda text: False
    d.apply_all()
    assert words(e)[0] == "abc 1"
    w.ask = lambda text: True
    d.apply_all()
    assert words(e) == ["xyz 1", "xyz 2", "xyz 3", "xyz 4"]
    # The visible scope is the one seen when the dialog opened, even after rows drop out.
    fill(e, "abc 1", "def", "abc 3")
    e.find.setText("abc")
    d = dialog(e, "abc", "xyz")
    d.scope.setCurrentIndex(1)
    d.preview()
    d.next()
    d.one()
    assert [d.rows[d.place[rid]]["text"] for rid, _ in d.results] == ["abc 3"]


def test_stale_preview_is_refreshed(film):
    app, w = film
    e = w.editor
    fill(e, "abc", "def")
    d = dialog(e, "abc", "xyz")
    e.table.item(1, 3).setText("abc moi")
    d.apply()
    assert words(e) == ["abc", "abc moi"] and len(d.results) == 2
    d.apply()
    assert words(e) == ["xyz", "xyz moi"]
    d.key.setText("xyz")
    assert not d.results and not d.all_checked.isEnabled()


def test_failed_save_restores_everything(film, monkeypatch):
    app, w = film
    e = w.editor
    first = fill(e, SOUP, "toup 123", "Thừa")
    e.remove_rows(first, [2], "test")
    before, step = e.rows(), e.snapshot
    e.receipt.setText("ghi chú")
    d = dialog(e, "toup 123", "soup cua")
    real = w.workspace.flush
    monkeypatch.setattr(w.workspace, "flush", lambda force=False: False)
    d.apply()
    assert e.rows() == before and e.snapshot == step and e.undo_button.isEnabled()
    assert e.receipt.text() == "ghi chú" and "thử lại" in d.note.text() and d.results
    monkeypatch.setattr(w.workspace, "flush", real)
    d.apply()
    assert words(e) == ["Hôm nay tôi ăn soup cua ở nhà.", "soup cua"]
    # Undo returns to before the replacement, then to the older step.
    w.ask = lambda text: True
    e.undo_review()
    assert e.rows() == before
    e.undo_review()
    assert e.rows() == first


def test_time_order_without_button(film):
    app, w = film
    e = w.editor
    fill(e, "một", "hai", "ba", "bốn")
    names = {b.text() for b in e.findChildren(QPushButton)}
    assert "Khôi phục Timeline" not in names and {"Rà Soát OCR", "Tìm và thay thế…"} <= names
    assert e.limit35.isHidden() and e.percent35.isHidden() and not e.table.isColumnHidden(4)
    header = e.table.horizontalHeader()
    for col in (0, 1):
        header.sectionClicked.emit(4)
        assert reordered(e)
        header.sectionClicked.emit(col)
        assert not reordered(e)
    e.table.setCurrentCell(0, 3)
    e.modify("merge")  # allowed again once the order is by time
    assert words(e)[0] == "một hai"


def test_ocr_filter_is_never_silent(film):
    app, w = film
    e = w.editor
    fill(e, "một", "hai", "ba")
    menu = header_menu(e, 4)
    assert "Dưới 70%" in [a.text() for a in menu.actions()]
    next(a for a in menu.actions() if a.text() == "Dưới 70%").trigger()
    assert e.total317.text() == "2 / 3" and "OCR < 70%" in e.filter_note.text()
    assert not e.clear_filter.isHidden()
    e.clear_filter.click()
    assert e.total317.text() == "3 / 3" and e.filter_note.isHidden() and e.clear_filter.isHidden()
    assert [e.table.item(i, 0).text() for i in range(3)] == ["1", "2", "3"]
    choose_limit(e, 0)


@pytest.mark.parametrize("light", [0, 1])
def test_english_and_themes(film, light):
    app, w = film
    look = w.appearance
    try:
        look.theme.setCurrentIndex(light)
        look.language.setCurrentIndex(1)
        e = w.editor
        fill(e, "abc", "def")
        e.find.setText("abc")
        d = dialog(e, "abc", "xyz")
        d.show()
        d.apply()
        app.processEvents()
        shown = {b.text() for b in d.findChildren(QPushButton)}
        assert {"Find next", "Find previous", "Replace checked rows", "Replace all in scope", "Delete phrase…"} <= shown
        assert "Back to time order" in [a.text() for a in header_menu(e, 4).actions()]
        d.close()
    finally:
        look.language.setCurrentIndex(0)
        look.theme.setCurrentIndex(0)


def test_cleaning_preview_shows_reasons_and_undo(film, monkeypatch, tmp_path):
    from app.review33 import Details
    from core import cleaning302 as c
    app, w = film
    e = w.editor
    line = "Ta sẽ đưa nàng về nhà trước khi trời tối."
    e.fill([dict(cue(i, i + 1, t, conf), id=10 + i) for i, (t, conf) in enumerate(
        [(line, .95), ("a U I", .4), (line.replace("trước", "trưóc"), .6), ("Vâng, đi thôi!", .9), ("Vâng, đi thôi nào!", .9)])])
    before = e.rows()
    cfg = c.snapshot314(root=tmp_path / "rules")
    ds = c.analyze(before, cfg)
    d = Details(e, before, [(x["group"], x["best"]) for x in ds], ds, cfg)
    actions = [d.table.item(i, 0).text() for i in range(d.table.rowCount())]
    assert actions == ["Gộp", "Xóa", "Cần duyệt", "Cần duyệt"]
    reason = d.table.item(0, 7).text()
    assert "Giống 97%" in reason and "00:00:00,000 → 00:00:03,000" in reason
    d.table.selectAll()
    d.flip()
    assert d.table.item(0, 0).checkState() == Qt.Unchecked == d.table.item(1, 0).checkState()
    d.reset()
    monkeypatch.setattr(c, "learned", lambda *_: None)
    monkeypatch.setattr(w, "require", lambda: dict(duration=100))
    d.finish()
    assert words(e) == [line, "Vâng, đi thôi!", "Vâng, đi thôi nào!"]
    w.ask = lambda text: True
    e.undo_review()
    assert e.rows() == before


def test_cleaning_preview_sorts_by_what_needs_review(film, monkeypatch, tmp_path):
    from app.review33 import Details
    from core import cleaning302 as c
    app, w = film
    e = w.editor
    line = "Ta sẽ đưa nàng về nhà trước khi trời tối."
    e.fill([dict(cue(i, i + 1, t, conf), id=10 + i) for i, (t, conf) in enumerate(
        [(line, .95), ("a U I", .4), (line.replace("trước", "trưóc"), .6), ("Vâng, đi thôi!", .9), ("Vâng, đi thôi nào!", .8)])])
    before = e.rows()
    cfg = c.snapshot314(root=tmp_path / "rules")
    ds = c.analyze(before, cfg)
    d = Details(e, before, [(x["group"], x["best"]) for x in ds], ds, cfg)
    t = d.table
    head = t.horizontalHeader()

    def shown(col=0):
        order = sorted(range(t.rowCount()), key=t.verticalHeader().visualIndex)
        return [t.item(i, col).text() for i in order]

    by_time = shown(1)
    assert "2 cần duyệt" in d.note.text()
    head.sectionClicked.emit(0)
    assert shown() == ["Cần duyệt", "Cần duyệt", "Xóa", "Gộp"]
    head.sectionClicked.emit(0)
    assert shown() == ["Gộp", "Xóa", "Cần duyệt", "Cần duyệt"]
    head.sectionClicked.emit(0)
    # Approving a sorted row changes that row, and it leaves the review group.
    first = next(i for i in range(t.rowCount()) if t.item(i, 0).text() == "Cần duyệt")
    text = t.item(first, 6).text()
    t.selectRow(first)
    d.change("approve")
    assert shown()[0] == "Cần duyệt" and shown(6)[0] != text and "1 cần duyệt" in d.note.text()
    for col in (7, 4, 3, 1):
        head.sectionClicked.emit(col)
    assert shown(1) == by_time
    head.sectionClicked.emit(7)
    scores = [s for s in shown(7) if s.startswith("Giống")]
    assert scores == sorted(scores) and [s for s in shown(7)][:len(scores)] == scores
    head.sectionClicked.emit(5)  # text columns stay as they are
    monkeypatch.setattr(c, "learned", lambda *_: None)
    monkeypatch.setattr(w, "require", lambda: dict(duration=100))
    d.finish()
    assert words(e) == [line, "Vâng, đi thôi!", "Vâng, đi thôi nào!"]  # saved in time order


def test_305_lines_with_roles(film, tmp_path):
    """Synthetic stand-in for the private 305-line file: labels never become dialogue."""
    from core import transcript310 as tr
    from core.subtitle_manager import stamp
    app, w = film
    e = w.editor
    text = "".join(f"{i * 2 + 1}\n{stamp(i * .02)} --> {stamp(i * .02 + .02)}\n[Vai {'ABC'[i % 3]}] Câu toup số {i}\n\n" for i in range(305))
    rows, _, _ = tr.parse(text, 8, mode="srt")
    e.fill(rows)
    before = e.rows()
    d = dialog(e, "toup", "soup")
    assert len(d.results) == 305
    d.apply_all()
    after = saved(w)
    assert len(after) == 305 and not any("Vai" in r["text"] or "toup" in r["text"] for r in after)
    keys = ("id", "start", "end", "speaker")
    assert [[r[k] for k in keys] for r in after] == [[r[k] for k in keys] for r in before]
    assert [r["speaker"] for r in after[:3]] == ["A", "B", "C"]
