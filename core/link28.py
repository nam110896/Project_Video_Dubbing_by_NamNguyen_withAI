"""Optional dedicated rclone remote. No tokens enter a project or log."""
import os,re,json,subprocess,tempfile,time
from pathlib import Path
from urllib.parse import urlsplit
from .drive229 import web_folder,DATA

def folder_id(link):
    path=urlsplit(web_folder(link)).path
    match=re.fullmatch(r'/drive/(?:u/\d+/)?folders/([a-zA-Z0-9_-]+)/?',path)
    if not match:raise ValueError("Dán link thư mục Google Drive hợp lệ.")
    return match[1]

def ready(exe):
    return bool(exe and Path(exe).is_absolute() and Path(exe).name.lower() in ('rclone.exe','rclone') and Path(exe).is_file())

def diagnosis(msg,operation):
    msg=msg.lower()
    cases=[
        (("rate_limit_exceeded","sign-in rate limit","sign in rate limit"),"403 rate_limit_exceeded • Google giới hạn đăng nhập rclone. Thử lại sau hoặc chọn Mở Drive và chọn file."),
        (("storagequotaexceeded","storage quota"),"Drive đã hết dung lượng."),
        (("userratelimitexceeded","ratelimitexceeded","429"),"Drive giới hạn số yêu cầu. Thử lại sau."),
        (("invalid_grant","empty token","token expired","couldn't fetch token","no token","didn't find section","config file not found"),"Chưa kết nối rclone hoặc phiên đã hết hạn. Đăng nhập lại hoặc dùng trình duyệt."),
        (("insufficientfilepermissions","insufficientpermissions"),"Tài khoản chưa có quyền thao tác với thư mục này."),
        (("403",),"403 • Google từ chối yêu cầu. Xem mã lỗi trên trang đăng nhập hoặc kiểm tra quyền thư mục."),
        (("404","directory not found"),"Không tìm thấy thư mục hoặc tài khoản chưa có quyền xem."),
        (("immutable","already exists"),"Drive đã có tệp cùng tên khác nội dung. Đổi tên bản gửi để giữ cả hai."),
        (("no such host","dial tcp","timeout"),"Không kết nối được Drive. Kiểm tra mạng."),
    ]
    for keys,hint in cases:
        if any(k in msg for k in keys):return hint
    if operation=="config":return "Đăng nhập chưa hoàn tất. Nếu Google báo rate_limit_exceeded, dùng trình duyệt hoặc thử lại sau."
    return "Không xác minh được kết nối rclone. Dùng Mở Drive và chọn file để tải thủ công."

def browser_target(link,path):
    folder_id(link)
    src=Path(path)
    if not src.is_absolute() or src.suffix.lower()!='.mp4' or not src.is_file() or not src.stat().st_size:
        raise ValueError("Chọn MP4 có dữ liệu.")
    return web_folder(link),src

def run(exe,args,j,timeout=300,*,config=None):
    if not ready(exe):
        raise ValueError("Chọn rclone.exe từ bộ rclone chính thức trước.")
    cfg=config or DATA/'Drive28'/'rclone.conf'
    cfg.parent.mkdir(exist_ok=True,mode=0o700)
    if args[0]!='config' and (not cfg.is_file() or not cfg.stat().st_size):
        raise ValueError("Chưa có phiên rclone. Chọn Mở Drive và chọn file để tải qua trình duyệt.")
    j.phase={"config":"Đăng nhập Google","about":"Xác minh tài khoản","lsf":"Đọc thư mục","lsjson":"Kiểm tra Drive","copyto":"Gửi MP4"}.get(args[0],"Drive")
    cmd=[exe,*args,'--config',str(cfg),'--ask-password=false','--retries','3']
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        j.check()
        p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        j.process=p; start=time.monotonic()
        try:
            while p.poll() is None:
                j.check()
                if time.monotonic()-start>timeout:raise ValueError("Drive timeout. Kiểm tra kết nối và thử lại.")
                time.sleep(.15)
            j.check()
            if p.returncode:
                err.seek(0);msg=err.read().decode('utf8','replace').lower()
                reason=diagnosis(msg,args[0])
                raise ValueError(f"Drive • {j.phase} • {reason} (rclone {p.returncode})")
            out.seek(0);return out.read().decode('utf8')
        finally:
            if p.poll() is None:p.kill();p.wait()
            j.process=None

def login(exe,j):
    root=DATA/'Drive28'
    root.mkdir(exist_ok=True,mode=0o700)
    j.report(0,"Đăng nhập Google • Nếu gặp 403, nhấn Tạm dừng rồi chọn Mở Drive và chọn file.")
    with tempfile.TemporaryDirectory(dir=root) as td:
        stage=Path(td)/'rclone.conf'
        run(exe,['config','create','vietdub28','drive','scope','drive','config_is_local','true','--non-interactive=false'],j,600,config=stage)
        run(exe,['about','vietdub28:','--json'],j,60,config=stage)
        j.check()
        stage.replace(root/'rclone.conf')
    return 'Đã cấu hình tài khoản Google Drive • Kiểm tra link trước khi gửi.'

def check(exe,link,j):
    fid=folder_id(link)
    data=json.loads(run(exe,['lsjson','vietdub28:','--stat','--drive-root-folder-id',fid],j))
    if not data.get('IsDir') or data.get('ID') not in (None,'',fid):raise ValueError('Drive: Sai thư mục')
    run(exe,["lsf","vietdub28:","--max-depth","1","--dirs-only","--drive-root-folder-id",fid],j)
    return 'Drive • '+fid

def upload(exe,link,path,j):
    src=Path(path)
    if src.suffix.lower()!='.mp4' or not src.is_file() or not src.stat().st_size:raise ValueError('Chọn MP4 có dữ liệu.')
    fid=folder_id(link)
    before=src.stat()
    check(exe,link,j)
    target='vietdub28:'+src.name
    flags=['--drive-root-folder-id',fid]
    j.report(.05,'Upload • '+src.name)
    run(exe,['copyto',str(src),target,'--immutable','--checksum',*flags],j,86400)
    j.report(.95,'Kiểm tra MP4 trên Drive')
    meta=json.loads(run(exe,['lsjson',target,'--stat','--hash',*flags],j))
    if meta.get('Size')!=before.st_size or not meta.get('ID') or src.stat().st_mtime_ns!=before.st_mtime_ns:
        raise ValueError('Chưa xác minh được MP4 trên Drive. Giữ file trên máy.')
    j.report(1,'Upload OK')
    return 'Đã tải lên Google Drive • '+src.name+' • '+meta['ID']
