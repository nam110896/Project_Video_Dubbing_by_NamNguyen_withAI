"""Share a translation request between foreground review and the queue."""
from PySide6.QtWidgets import QDialog
from .widgets import *
from core.translate import LANG, GOOGLE, source_text, translate
from core.local_review import MODELS
from core.google_modes import FREE,translation_credential
from core.offline_nmt import NAME as NMT, PAIRS, pair_path
from core import transcript310 as tr
from core.subtitle_manager import validate, transcript_txt
from config.settings import digest
import json

PROVIDERS=[GOOGLE,*MODELS,NMT,FREE]

def setup(editor,language=None,queue=False,render=False):
    m=editor.m
    rows=editor.rows()
    validate(rows,m.require()['duration'])
    from .ai_manager import default_index
    d=QDialog(editor)
    d.setWindowTitle("Dịch thuật")
    box=QVBoxLayout(d)
    src=combo(list(LANG))
    dest=combo([k for k,v in LANG.items() if v and (not render or v in ('vi','en'))])
    old=getattr(editor,'last310',{})
    src.setCurrentText(language or old.get('language') or m.ocr.engine.currentText().split(' •')[0])
    if not m.restarting:
        try:
            meta=json.loads((m.workspace.home/'Transcript'/'source.json').read_text('utf8'))
            if meta['kind'] in ('YouTube','WebVTT'):
                from core.reader28 import guess
                detected=guess(' '.join(r['text'] for r in rows[:10]))
                src.setCurrentText(next((k for k,v in LANG.items() if v==detected),'Tự nhận diện'))
        except (OSError,KeyError,ValueError):pass
    dest.setCurrentText(old.get('dest','Anh' if src.currentText()=='Việt' else 'Việt'))
    provider=combo(['Google Cloud Translation v2','Ollama • Qwen3 4B','Ollama • Qwen3 8B',MODELS[2],'Ollama • Qwen3 latest',NMT,FREE])
    provider.setCurrentIndex(getattr(editor,'translation_index',default_index()))
    row(box,label("Dịch bằng"),provider)
    row(box,label("From"),src,label("To"),dest)
    scope=combo(["Dịch toàn bộ","Dịch dòng đã chọn","Dịch dòng còn thiếu"])
    if not queue and m.restarting and old.get("ids"):
        scope.setCurrentIndex(2 if old.get("missing") else 1)
    if not queue:box.addWidget(scope)
    key=QLineEdit()
    key.setEchoMode(QLineEdit.Password)
    m.lab.cloud_refresh(key)
    box.addWidget(key)
    status=label(m.lab.cloud_message())
    def manage(save):
        (m.lab.save_cloud if save else m.lab.forget_cloud)(key)
        status.setText(m.lab.cloud_message())
    save=btn("Lưu khóa",lambda:manage(True))
    forget=btn("Quên khóa",lambda:manage(False))
    row(box,save,forget)
    box.addWidget(status)
    info=label("")
    box.addWidget(info)
    def toggle(*_):
        idx=provider.currentIndex()
        for w in (key,status,save,forget):w.setVisible(idx==0)
        info.setText(f"{len(rows)} rows • {sum(len(r['text']) for r in rows):,} chars • "+("Google Cloud • API • $ " if idx==0 else "Google Web • Online" if idx==6 else "Offline"))
    provider.currentIndexChanged.connect(toggle)
    toggle()
    def accept():
        i=provider.currentIndex()
        a,b=src.currentText(),dest.currentText()
        model=PROVIDERS[i]
        if a==b:return m.info("Chọn hai ngôn ngữ khác nhau.")
        if i in (1,2,4):
            from core.ai_inventory import local_models,tags
            if model not in local_models() and model not in (tags() or {}):return m.info("Ollama • "+model+" • Kiểm tra model cục bộ.")
        if i==3:
            from core.builtin_qwen import ready
            if not ready():return m.info("Qwen3 • Cài AI")
        if model==NMT:
            if b!='Việt' or a not in PAIRS:return m.info("NMT • Chinese, Japanese, Korean, English → Vietnamese")
            try:
                for pair in (PAIRS[a],'en_vi'):pair_path(pair)
            except ValueError as e:return m.info(str(e))
        chosen=editor.selected() if scope.currentIndex()==1 else list(range(len(rows)))
        if not queue and m.restarting and scope.currentIndex()==1:chosen=old.get("ids",chosen)
        if not chosen:return m.info("Hãy chọn dòng.")
        if model in (GOOGLE,FREE):
            if not i and not m.lab.cloud_value(key):return m.info("Nhập khóa Google Cloud Translation API vào ô Google Cloud.")
            if not m.ask(f"{model} • {a} → {b} • {len(chosen)} rows\n"+("Gửi phụ đề tới Google, có thể tính phí kể cả khi dừng?" if not i else "Gửi phụ đề đến Google Web qua Internet?")):return
            if not i and not m.lab.save_cloud(key):return
            if not i and queue and m.lab._cloud_error:return m.info(m.lab.cloud_message())
        editor.translation_index=i
        editor.last310=dict(idx=i,language=a,dest=b,ids=chosen,missing=scope.currentIndex()==2)
        d.accept()
    row(box,btn("Hủy",d.reject),btn("Add to Queue" if queue else "Dịch thuật",accept,True))
    ok=d.exec()
    key.clear()
    d.deleteLater()
    if ok:return editor.last310

def open_translation(editor,language=None):
    cfg=setup(editor,language)
    if cfg:start(editor.m,cfg)

def start(m,cfg,queue=False,render=False):
    editor=m.editor
    current=editor.rows()
    root=tr.directory(m)
    path=root/'translation.json'
    a,b=cfg['language'],cfg['dest']
    target=LANG[b]
    model=PROVIDERS[cfg['idx']]
    secret=(translation_credential() if queue else m.lab._cloud_session) if model==GOOGLE else ''
    if queue and model==GOOGLE and not secret:raise ValueError("Google Cloud • Lưu khóa")
    origin=current
    try:
        prior=json.loads(path.read_text('utf8'))
        if prior['output']==tr.identity(current) and prior['source_lang']==a and (not cfg['missing'] or prior['target']==b):
            origin=prior['rows']
    except (OSError,ValueError,KeyError,TypeError):pass
    validate(origin,m.video['duration'])
    if len(origin)!=len(current) or any((x["start"],x["end"],x["speaker"])!=(y["start"],y["end"],y["speaker"]) for x,y in zip(origin,current)):raise ValueError("Timeline changed")
    plan=[i for i in cfg['ids'] if not cfg['missing'] or current[i]['text']==origin[i]['text']]
    if not plan:raise ValueError('Không còn dòng cần dịch.')
    cache=root/('cache_'+digest([tr.identity(origin),a,b,model]))
    if cache.is_symlink() or getattr(cache,"is_junction",lambda:False)():raise ValueError("Invalid cache")
    cache.mkdir(exist_ok=True)
    def work(job):
        job.translation_cache310=cache
        return translate([origin[i] for i in plan],a,model,secret,job,target)
    def done(changes):
        result=current.copy()
        for i,(_,r) in zip(plan,changes,strict=True):result[i]=dict(current[i],text=r['text'],uncertain=r.get('uncertain',False))
        tr.archive(m,current,'before_translation')
        if not (root/'original.txt').exists():transcript_txt(root/'original.txt',origin)
        if queue:editor.fill(result)
        elif not editor.suggest(current,[([x],y) for x,y in zip(current,result)],f"{a} → {b} • {model}"):return
        applied=editor.rows()
        tr.atomic(path,json.dumps(dict(rows=origin,translated=applied,target=b,source_lang=a,output=tr.identity(applied)),ensure_ascii=False))
        output=root/(Path(m.video['path']).stem+'_'+target+'.txt')
        transcript_txt(output,applied)
        if not queue and target in ('vi','en') and m.studio.language.currentIndex()!=int(target=='en'):
            if m.ask("Giọng AI → "+b+"?"):m.studio.language.setCurrentIndex(int(target=='en'))
        if not m.workspace.flush(True):raise ValueError(m.status.text())
        if queue:
            if render:
                m.cfg['translated310']=tr.identity(applied)
                m.db.change(m.i,config=json.dumps(m.cfg,ensure_ascii=False))
                m.generate(False,direct_mp4=True)
            else:m.result30=str(output)
    if queue:m.run(work,done,no_retry=True)
    else:m.run(work,done,stage='translate',args=cfg,no_retry=True)
