"""Lock the user-visible surface of 3.1.8: tabs, buttons and queue modes may grow, never shrink."""
import json
import os
from collections import Counter
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QCheckBox, QPushButton

BASELINE = Path(__file__).with_name("baseline_surface.json")


# Removed on Nam's request of 2026-12-23. Clicking the STT or Bắt đầu header, or the
# header menu, gives the same result: tests/test_replace3110.py::test_time_order_without_button.
RETIRED = {"Biên tập": ["Khôi phục Timeline"]}


def labels(widget):
    found = [w.text() for kind in (QPushButton, QCheckBox) for w in widget.findChildren(kind)]
    return sorted(Counter(t for t in found if t).elements())


class DefaultPrefs:
    """Ignore the tester's saved language and theme so labels match the Vietnamese baseline."""
    def __init__(self, *args): pass
    def value(self, key, default=None, type=None): return default
    def setValue(self, key, value): pass
    def sync(self): pass


def surface():
    from app import appearance28
    real, appearance28.QSettings = appearance28.QSettings, DefaultPrefs
    from app.dashboard30 import Dashboard
    from app.main_window import Window
    from core import queue30

    app = QApplication.instance() or QApplication([])
    window, dashboard = Window(), Dashboard()
    try:
        tabs = [window.tabs.tabText(i) for i in range(window.tabs.count())]
        return dict(
            queue_modes=sorted(queue30.MODES),
            tabs=tabs,
            tab_controls={name: labels(window.tabs.widget(i)) for i, name in enumerate(tabs)},
            dashboard=labels(dashboard),
        )
    finally:
        appearance28.QSettings = real
        dashboard.close()
        window.close()
        app.processEvents()


def test_no_control_tab_or_queue_mode_disappeared():
    old, now = json.loads(BASELINE.read_text("utf-8")), surface()
    assert set(old["queue_modes"]) <= set(now["queue_modes"])
    assert [t for t in now["tabs"] if t in old["tabs"]] == old["tabs"]
    for name, wanted in old["tab_controls"].items():
        missing = Counter(wanted) - Counter(now["tab_controls"][name]) - Counter(RETIRED.get(name, []))
        assert not missing, f"{name}: {sorted(missing)}"
    missing = Counter(old["dashboard"]) - Counter(now["dashboard"])
    assert not missing, f"dashboard: {sorted(missing)}"


if __name__ == "__main__":
    BASELINE.write_text(json.dumps(surface(), ensure_ascii=False, indent=1) + "\n", "utf-8")
