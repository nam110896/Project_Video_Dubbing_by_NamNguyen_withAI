"""Translate presentation only. Preserve project keys, input text and model IDs."""
import re
from PySide6.QtCore import QSettings,QEvent,QObject,Qt
from PySide6.QtWidgets import (QDialog,QLineEdit,QPlainTextEdit,QLabel,QAbstractButton,QGroupBox,QTableWidget,QComboBox,
    QStyledItemDelegate,QStylePainter,QStyleOptionComboBox,QStyle,QHBoxLayout,QWidget,QApplication,QMessageBox)
from .english28 import TEXT
TEXT.update({"Nhiễu và cụm đa nghĩa":"Noise and ambiguous phrases","Chỉ dòng gộp":"Merged rows only","Chỉ dòng xóa":"Deleted rows only","Lọc liên kết, số rời và ký tự nhiễu":"Remove links, standalone numbers and OCR noise",
"Cân bằng và Chuyên sâu chọn sẵn các sửa đổi, xóa nhiễu và gộp trùng ở mốc đầu. Bỏ chọn để giữ dòng gốc. An toàn chỉ chuẩn hóa và gợi ý.":"Balanced and Deep preselect repairs, noise removal and duplicate merges at the earliest time. Uncheck to keep originals. Safe normalizes and suggests only.","Thử giọng • VI / EN":"Voice preview • VI / EN","Câu mẫu Việt":"Vietnamese sample","Tải và cài giọng Anh":"Download and install English voice","Đã cài Piper English":"Piper English installed","Tải giọng Anh":"Download English voice",'Đọc sách':'Audiobook','Đọc chữ':'OCR','Biên tập':'Editor','Giọng AI':'AI Voice','Xuất':'Export','Thử giọng':'Voice preview',
 'Anh':'English','Anh • Đa khung':'English • Multi-frame','Việt tự động':'Vietnamese • Auto','Việt • Đa khung':'Vietnamese • Multi-frame','Việt HD':'Vietnamese HD',
 'Trung giản thể':'Chinese (Simplified)','Trung phồn thể':'Chinese (Traditional)','Hàn':'Korean','Nhật':'Japanese',
 'Đoạn đọc':'Text','Số chữ':'Words','Ngắt':'Pause','STT':'No.','Lời thoại':'Dialogue','Trạng thái':'Status',
 'Chưa đăng nhập':'Signed out','Không thành công':'Failed','Hãy chọn video trước.':'Select a video first.','Đã dừng':'Paused','Đang xử lý…':'Processing…','Hoàn tất':'Completed',
 'Đóng':'Close','Sao chép thông báo':'Copy message','Chọn MP4 trước.':'Choose an MP4 first.',
 'Chuẩn • 16 bước':'Standard • 16 steps','Nhanh • 8 bước':'Fast • 8 steps','Đang tạm dừng và lưu tiến độ…':'Pausing and saving progress…',
 'Chọn file MP4 trên máy':'Choose a local MP4','Dán văn bản Việt – Anh hoặc nhập tệp TXT (UTF-8 / UTF-16 có BOM).':'Paste Vietnamese or English text, or import TXT (UTF-8 or UTF-16 with BOM).',
 'Tải trực tiếp dùng rclone với quyền Drive. Auto Process dùng thư mục đồng bộ bên dưới.':'Direct upload uses rclone with Drive access. Auto Process uses the synced folder below.',
 'rclone yêu cầu quyền toàn bộ Drive để ghi thư mục có sẵn. Đăng nhập bằng trình duyệt?':'rclone requests full Google Drive access to write to existing folders. Sign in via your browser?',
 'Edge TTS • Cho phép gửi các đoạn EN qua Internet?':'Edge TTS • Send English passages online?',
 'Đang đọc sách • Tạm dừng để giữ các đoạn đã hoàn tất.':'Reading book • Pause to keep finished segments.',
 'Sẵn sàng • Chỉ tạo những đoạn chưa có trong bộ nhớ đệm.':'Ready • Only uncached segments will be generated.',
 'Nhập văn bản hoặc chọn tệp TXT trước.':'Paste text or choose a TXT file first.',
 'Chưa có đoạn văn':'No segments','Thiếu Piper English. Chọn Cài giọng Anh hoặc chọn Edge TTS.':'Piper English missing. Install the voice or select Edge TTS.',
 'Chọn rclone.exe từ bộ rclone chính thức trước.':'Choose rclone.exe from the official distribution first.',
 'Dán link thư mục Google Drive hợp lệ.':'Paste a valid Google Drive folder URL.',
 'Mở thư mục trên Drive rồi sao chép liên kết.':'Open the Drive folder and copy its link.'})
TEXT.update({"Khôi phục bản trước":"Restore previous draft","Dọn dẹp dự án sách":"Clean book project","Thử ngay":"Retry now","Hoàn tác bảng":"Undo table edit","Gộp ≤ 15 chữ":"Merge ≤ 15 words","Mở nơi lưu sách":"Open book folder","Lưu trữ và khôi phục":"Storage and recovery","Giải phóng RAM sau khi xuất thành công":"Release RAM after export","Quét sạch • Chọn tệp cần dọn":"Cleanup • Select files","Kiểm tra và đồng bộ lại bản đọc":"Check and resync narration","Ưu tiên giọng Anh cho đoạn EN trong sách":"Prefer English voice for EN passages","Tự thử lại sau 20 giây • số lần tối đa (0 để tắt)":"Retry after 20 seconds • maximum attempts (0 disables)","Dọn đệm giọng sau khi xuất thành công • Ghép lại cần tạo lại giọng":"Clear speech cache after export • merging again requires synthesis"})
LIGHT="""
QWidget {background:#f4f7fb;color:#162e42;font-size:13px}
QLabel,QCheckBox {background:transparent;color:#183849}
QGroupBox,QTabWidget::pane {background:#fff;border:1px solid #c8d7e4;border-radius:8px;padding:8px}
QLabel#head,QGroupBox::title {color:#07695e;font-weight:600}
QPushButton,QComboBox,QLineEdit,QSpinBox,QDoubleSpinBox,QTabBar::tab {background:white;color:#163049;border:1px solid #afc5d7;border-radius:6px;padding:7px}
QPushButton:hover,QTabBar::tab:hover {background:#e1f1fa}
QPushButton#primary,QTabBar::tab:selected {background:#08796e;color:white;border-color:#08796e}
QPushButton#wipe {background:#ffeded;color:#8c2033}
QPushButton:disabled,QPushButton#primary:disabled,QComboBox:disabled {background:#e5ecf2;color:#667582}
QAbstractItemView,QPlainTextEdit,QTextEdit {background:#fff;color:#173249;selection-background-color:#08796e;selection-color:white;gridline-color:#d2dee7}
QHeaderView::section {background:#dce8f2;color:#183849;padding:5px}
QProgressBar {background:#deebf5;color:#132c40;text-align:center;border:0}
QProgressBar::chunk {background:#56c6b2}
"""
TEXT.update({"MP4 • Giọng AI nâng cao":"MP4 • Advanced AI voice","Rà Soát OCR":"Review OCR","Quét phụ đề + Thanh lọc":"Scan and clean subtitles"})
TEXT.update({
    "Cặp giống ≥70% cần duyệt":"Review pairs ≥70% similar",
    "Tìm và thay thế…":"Find and replace…", "Tìm và thay thế":"Find and replace",
    "Lọc nhanh theo lời thoại":"Filter dialogue", "Đang hiện / Tổng số dòng":"Visible / Total rows",
    "Tìm tất cả":"Find all", "Tìm tiếp":"Find next", "Thay một":"Replace once",
    "Thay tất cả đã tích":"Replace all checked", "Tìm kiếm":"Find", "Thay bằng":"Replace with",
    "Ưu tiên giọng Anh cho đoạn EN trong sách":"Prefer the English voice for English passages",
    "Tìm trước, sau đó chọn thay một vị trí hoặc các dòng đã tích.":"Find first, then replace one occurrence or all checked rows.",
    "Đã đến cuối. Nhấn Tìm tiếp để bắt đầu lại.":"Reached the end. Select Find next to restart.",
    "Phân biệt hoa thường":"Match case", "Nguyên từ":"Whole word", "Dùng danh sách TXT":"Use TXT list",
    "Thêm cặp":"Add pair", "Lưu từ điển":"Save dictionary", "Sau thay thế":"After replacing",
    "Toàn bộ transcript":"Whole transcript", "Dòng đang hiện":"Visible rows", "Dòng đã chọn":"Selected rows",
    "Mỗi dòng một cặp, ví dụ toup 123 = soup cua":"One pair per line, for example toup 123 = soup cua",
    "Lọc theo OCR":"Filter by OCR", "Hiện dòng có độ tin cậy dưới (%)":"Show rows with confidence below (%)",
    "Tìm":"Find", "Thay":"Replace", "Tìm trước":"Find previous", "Thay các dòng đã tích":"Replace checked rows",
    "Thay tất cả trong phạm vi":"Replace all in scope", "Xóa cụm từ…":"Delete phrase…", "Số lần":"Matches",
    "Câu chứa kết quả đang chọn":"Line with the current match", "Hiện dòng vừa sửa":"Show edited rows", "Bỏ lọc":"Clear filters",
    "Về thứ tự thời gian":"Back to time order", "Nhập từ cần tìm.":"Enter text to find.",
    "Tất cả OCR":"All OCR", "Dưới 50%":"Below 50%", "Dưới 70%":"Below 70%", "Dưới 80%":"Below 80%", "Dưới 90%":"Below 90%", "Tùy chỉnh":"Custom",
    "Không tìm thấy trong phạm vi đã chọn.":"No match in the selected scope.",
    "Thay bằng (để trống = chỉ bỏ cụm từ đang tìm)":"Replace with (empty = remove only the phrase)",
    "Mọi dòng sẽ hết chữ nên chưa thay gì. Bỏ tích dòng cần giữ.":"Every row would be empty, so nothing was changed. Uncheck the rows to keep.",
    "Điểm giống / Thời gian / Lý do":"Similarity / Time / Reason", "Tích / bỏ tích":"Check / uncheck",
})
EDITOR=[(re.compile(a),b) for a,b in (
    (r"^Đang lọc: ","Filtered by: "),
    (r"^Đã sửa, (\d+) dòng đang bị ẩn bởi bộ lọc$",r"Edited, \1 rows hidden by the filter"),
    (r"^Đã lưu thay đổi ở (\d+) dòng\.$",r"Saved changes in \1 rows."),
    (r"^Đã lưu thay đổi ở (\d+) dòng\. Đã xóa (\d+) dòng hết chữ\.$",r"Saved changes in \1 rows. Deleted \2 empty rows."),
    (r"^(\d+) vị trí • (\d+) dòng • (\d+) dòng sẽ đổi\. Bỏ tích để giữ nguyên\.",r"\1 matches • \2 rows • \3 rows will change. Uncheck to keep."),
    (r"(?<=keep\.) Chỉ bỏ cụm từ đang tìm, giữ phần còn lại của câu\."," Removes only the phrase and keeps the rest of the line."),
    (r"(?<=keep\.) Thay bằng khoảng trắng\."," Replacing with a space."),
    (r"(?<=\.) (\d+) dòng hết chữ sẽ bị xóa\.$",r" \1 rows with no words left will be deleted."),
    (r"^(\d+) dòng không còn chữ sau khi thay sẽ bị xóa\. Tiếp tục\?$",r"\1 rows have no words left after replacing and will be deleted. Continue?"),
    (r"^(\d+) mục hiển thị • (\d+) dòng ban đầu • (\d+) thay đổi • (\d+) cần duyệt \(nhấp tiêu đề Áp dụng để đưa lên đầu\)$",r"\1 shown • \2 original rows • \3 changes • \4 need review (click the Apply header to bring them to the top)"),
    (r"^(\d+) vị trí • (\d+) dòng\. Nhập nội dung thay để bật các nút Thay\.$",r"\1 matches • \2 rows. Enter a replacement to enable the Replace buttons."))]
def known(s):
    """Editor messages that contain numbers."""
    out=s
    for pattern,new in EDITOR:out=pattern.sub(new,out)
    return out if out!=s else None

def translate(s):
    if s in TEXT:return TEXT[s]
    s=s.replace("% + giọng 100%. Tự lưu âm thanh mỗi 5 phút phim và dùng lại khi xuất tiếp. Giữ hình H.264, HEVC hoặc AV1 khi tương thích.","% + 100% narration. Audio is cached every five minutes. Compatible H.264, HEVC and AV1 streams are copied.")
    for suffix in (" (%)"," %"):
        if s.endswith(suffix) and s[:-len(suffix)] in TEXT:
            return TEXT[s[:-len(suffix)]]+suffix
    for a,b in ((" • dự kiến "," • estimated "),(" câu cùng lúc. Chỉnh tại Property."," concurrent lines. Adjust in Property."),(" • trần đã đặt "," • configured limit "),(" • máy dự kiến chạy "," • estimated "),(" câu cùng lúc."," concurrent lines."),(" câu, "," lines, "),(" ký tự. "," characters. "),("Có thể tính phí kể cả khi dừng. App không biết hạn mức còn lại.","Charges may apply even if you stop. Remaining quota is unknown.")):
        s=s.replace(a,b)
    if "\n" in s:return "\n".join(translate(line) for line in s.split("\n"))
    for a,b in (("Auto Process • Tạo giọng và xuất MP4 ","Auto Process • Generate speech and export MP4 "),("Bình thường","Standard"),("Nhanh • Âm gốc ","Fast • Original audio "),("% + giọng lồng 100%. Áp dụng cho cả xuất thủ công và Auto Process.","% + narration 100%. Applies to manual export and Auto Process."),("Dự kiến theo bộ đọc (các vai dùng chung) • ","Estimated concurrency by engine (shared by roles) • "),("Vùng né watermark • ","Watermark exclusion • "),(" dòng   •   "," lines   •   "),(" ký tự   →   Tiếng Việt"," characters   →   Vietnamese"),("Gửi ","Send "),(" ký tự phụ đề đến Google Cloud Translation để dịch? Có thể phát sinh phí. Hủy giữa chừng vẫn có thể tính phí phần đã gửi."," subtitle characters to Google Cloud Translation? Charges may apply even if you cancel."),(" quy tắc • "," rules • "),(" chờ duyệt • "," pending • "),(" đã học • "," learned • "),(" kết quả"," results"),("Việt • Đa khung","Vietnamese • Multi-frame"),("Nhanh","Fast"),('MP4 Bình thường','Standard MP4'),('MP4 Nhanh','Fast MP4'),('Đã xuất •','Exported •'),('Không thành công','Failed'),('Lỗi:','Error:'),('Bước gần nhất','Last step'),('Thời gian xử lý','Elapsed'),('Đã chạy','Elapsed'),('Còn khoảng','Remaining'),('Đang ước tính…','Estimating…'),('đoạn • Tối đa 15 chữ/đoạn','segments • Up to 15 words each'),('Xóa đã chọn','Delete selected'),('lần/giây','scans/s'),('Tạo giọng và xuất','Generate and export'),('Âm gốc','Original audio'),('Dùng thông số trong Trộn âm','Use Audio Mix settings'),('Đã lưu dự án sách','Book project saved'),('Dừng tại Biên tập','Stop at Editor'),('Đã giữ tiến độ sách','Book progress saved'),('Bỏ đầu/cuối','Skip intro/outro'),('tin cậy','confidence'),('Vùng chữ (trái/trên/phải/dưới)','Region (left/top/right/bottom)'),('Gộp OCR','Merge OCR'),('Lọc rác','Filter noise'),('Thanh lọc trước/sau','Clean before/after'),('Tắt','Off'),('Bật','On')):
        s=s.replace(a,b)
    return s

class Choices(QStyledItemDelegate):
    def displayText(self,value,locale):
        return translate(str(value)) if self.parent().property('english28') else str(value)

class Appearance(QObject):
    def __init__(self,m):
        super().__init__(m)
        self.m=m
        self.pref=QSettings('VietDubPro','Appearance28')
        self.original=m.styleSheet()
        self.tabs=[m.tabs.tabText(i) for i in range(m.tabs.count())]
        m.tab_keys=self.tabs
        self.language=QComboBox();self.language.addItems(['Tiếng Việt','English'])
        self.theme=QComboBox();self.theme.addItems(['Dark','Light / Shine'])
        bar=QWidget();lay=QHBoxLayout(bar)
        for text,w in [('Language / Ngôn ngữ',self.language),('Theme / Giao diện',self.theme)]:
            lay.addWidget(QLabel(text));lay.addWidget(w)
        m.options.box.insertWidget(0,bar)
        for w,k in [(self.language,'language'),(self.theme,'theme')]:
            w.setCurrentIndex(int(self.pref.value(k,0,type=int)==1))
            w.currentIndexChanged.connect(self.apply)
        self.en=False
        self.widgets=m.findChildren(QAbstractButton)+m.findChildren(QLabel)+m.findChildren(QGroupBox)
        self.labels={}
        self.combos=[]
        for w in m.findChildren(QComboBox):
            if w.isEditable() or w is m.navigation or w in (self.language,self.theme):continue
            if any(translate(w.itemText(i))!=w.itemText(i) for i in range(w.count())):
                w.setItemDelegate(Choices(w));self.combos.append(w)
        self.headers=[(h,h.text()) for t in m.findChildren(QTableWidget) for i in range(t.columnCount()) if (h:=t.horizontalHeaderItem(i))]
        self.styles={w:w.styleSheet() for w in m.findChildren(QLabel) if w.styleSheet()}
        QApplication.instance().installEventFilter(self)
        self.apply()

    def update_label(self,w):
        if w is getattr(self.m.editor,"source310",None):return
        group=isinstance(w,QGroupBox)
        s=w.title() if group else w.text()
        old,last=self.labels.get(w,(s,s))
        if s!=last:old=s
        new=(known(old) or translate(old)) if self.en else old
        self.labels[w]=(old,new)
        if s!=new:(w.setTitle if group else w.setText)(new)

    def apply(self,*_):
        m=self.m
        self.en=self.language.currentIndex()==1
        light=self.theme.currentIndex()==1
        self.pref.setValue('language',int(self.en));self.pref.setValue('theme',int(light))
        sheet=LIGHT if light else self.original
        if m.styleSheet()!=sheet:m.setStyleSheet(sheet)
        for w,s in self.styles.items():w.setStyleSheet('color:#175e67' if light else s)
        nav=m.navigation;nav.blockSignals(True);nav.clear()
        for i,s in enumerate(self.tabs):
            name=translate(s) if self.en else s
            m.tabs.setTabText(i,name);nav.addItem(name)
        nav.setCurrentIndex(m.tabs.currentIndex());nav.blockSignals(False)
        for w in self.widgets:self.update_label(w)
        for h,s in self.headers:
            try:h.setText(translate(s) if self.en else s)
            except RuntimeError:pass
        for w in self.combos:w.setProperty('english28',self.en);w.update()
        for w in m.findChildren(QLineEdit)+m.findChildren(QPlainTextEdit):
            if not w.placeholderText() or w is m.lab.google_key:continue
            s=w.property('original_hint') or w.placeholderText()
            w.setProperty('original_hint',s);w.setPlaceholderText(translate(s) if self.en else s)

    def owns_dialog(self,w):
        # A child window can have an owner without being a visual descendant.
        while w is not None:
            if w is self.m:return True
            w=w.parent()
        return False

    def eventFilter(self,w,e):
        if self.en:
            if e.type()==QEvent.Paint and isinstance(w,QComboBox) and w.property('english28') and not w.isEditable():
                opt=QStyleOptionComboBox();w.initStyleOption(opt)
                opt.currentText=translate(opt.currentText)
                painter=QStylePainter(w)
                painter.drawComplexControl(QStyle.CC_ComboBox,opt)
                painter.drawControl(QStyle.CE_ComboBoxLabel,opt);painter.end()
                return True
            if e.type() in (QEvent.Show,QEvent.Paint) and isinstance(w,(QLabel,QAbstractButton)) and w in self.labels:
                self.update_label(w)
            if e.type() in (QEvent.Show,QEvent.Paint) and isinstance(w,(QAbstractButton,QLabel)) and w not in self.labels and isinstance(w.window(),QDialog) and self.owns_dialog(w):
                value = TEXT.get(w.text()) or known(w.text())
                if value and value != w.text():w.setText(value)
            if e.type()==QEvent.Show and isinstance(w,QDialog) and self.owns_dialog(w):
                w.setWindowTitle(translate(w.windowTitle()))
                if isinstance(w,QMessageBox):w.setText(translate(w.text()))
                for group in w.findChildren(QGroupBox):group.setTitle(translate(group.title()))
                for table in w.findChildren(QTableWidget):
                    for i in range(table.columnCount()):
                        h=table.horizontalHeaderItem(i)
                        if h:h.setText(translate(h.text()))
                for field in w.findChildren(QLineEdit)+w.findChildren(QPlainTextEdit):
                    field.setPlaceholderText(translate(field.placeholderText()))
                for c in w.findChildren(QComboBox):
                    if not c.isEditable() and not c.property("english28") and any(c.itemText(i) in TEXT for i in range(c.count())):
                        c.setItemDelegate(Choices(c))
                        c.setProperty("english28",True)
        return False

TEXT.update({"Thanh lọc V2":"Transcript Cleaning V2","Cập nhật dữ liệu Thanh lọc":"Update cleaning data",
"An toàn • Chuẩn hóa, đề xuất":"Safe • Normalize and flag","Cân bằng • Sửa lỗi đã kiểm định":"Balanced • Verified replacements",
"Chuyên sâu • AI kiểm tra thêm":"Deep • AI-assisted review","Dữ liệu Thanh lọc • 3.0.2":"Cleaning dictionary • 3.0.2",
"Nhập Excel":"Import Excel","Học từ transcript":"Learn from transcripts","Lưu tên bảo vệ":"Save protected names",
"Duyệt làm gợi ý":"Approve as suggestion","Duyệt tự động":"Approve automatic fix","Xuất dữ liệu JSON":"Export JSON",
"Chờ duyệt":"Pending review","Đã học":"Learned","Quy tắc / Cần duyệt":"Rules / Review",
"Dùng gợi ý đã chọn":"Use selected suggestion","Giữ câu sau ở mốc đầu":"Keep later text at earliest time",
"Tất cả quy tắc":"All rules","Ưu tiên chạy thử":"Trial candidates","Có đề xuất":"Has changes","Cần duyệt":"Needs review"})
