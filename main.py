import sys, logging
from logging.handlers import RotatingFileHandler
from config.settings import ROOT, DATA, TITLE
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName(TITLE)
    app.setWindowIcon(QIcon(str(ROOT / "assets/app.ico")))
    logging.basicConfig(
        handlers=[
            RotatingFileHandler(
                DATA / "events.log", maxBytes=500000, backupCount=2, encoding="utf8"
            )
        ],
        level=logging.WARNING,
    )

    def hook(kind, error, tb):
        logging.error(
            "%s %s %s",
            kind.__name__,
            tb.tb_frame.f_code.co_name if tb else "",
            tb.tb_lineno if tb else "",
        )
        if "window" in globals():
            window.alert(error)
        else:
            QMessageBox.critical(
                None,
                TITLE,
                "Lỗi khởi động • " + kind.__name__ + " • " + str(error)[:240],
            )

    sys.excepthook = hook
    from app.main_window import Window

    app.setStyleSheet((ROOT / "assets/theme.qss").read_text("utf8"))
    window = Window()
    window.show()
    sys.exit(app.exec())
