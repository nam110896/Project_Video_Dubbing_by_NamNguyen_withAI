import re,unicodedata
URL=re.compile(r'(?:https?://|www\.)\S+|\b[\w.+-]+@[\w.-]+\.\w+',re.I)
OTHER=re.compile(r'[\u0370-\u052f\u0590-\u1bff\u2e80-\u9fff\uac00-\ud7ff\uf900-\ufaff\U00020000-\U0003134f]+')
HEADER=re.compile(r'^(?:chương|phần|phụ lục|chapter|part)\s+(?:\d+|[ivxlcdm]+|phần\s+[ivxlcdm]+)\b|^\d+\.\s+\D',re.I)
EN=set("""i you he she they it we me my your her his our their its an the to for in of on with by into from at as and but or not no yes this that these those what where when who how why which is am are be was were been being do did does would could may might should can have has had will shall must if then so than there here all any every some one two three good night morning afternoon evening hello hi hey love thank thanks please world welcome today now never always happy new year life people time work make know think go come want like read book chapter story name english vietnamese software engineering engineer machine learning language test tests case cases testing user task tester script expected behaviour behavior upload photos photo system update positive negative boundary value integration localisation localization switching elements check boxes drop down list result actual results priority data password login button email internet online offline google drive connection app option theme light dark shine file table text process plan code auto video audio settings""".split())
VN=set("anh em toi ban la va co cua cho khi hay trong mot nhu nay viet nguoi minh nguyen nam".split())
def language_parts(text):
    tokens=text.split()
    bare=[re.sub(r"^[^\w]+|[^\w]+$","",x).casefold() for x in tokens]
    english=guess(text)=='en' or not any(re.search('[À-ỹ]',x) or x in VN for x in bare) and any(x in EN for x in bare)
    last=None
    for t,x in zip(tokens,bare):
        tag='en' if english or (x in EN and x not in {"do","so","may","can","go","on","in","no","me","to","my","an","hay","am","em","it","co","he"}) else 'vi'
        if x in VN or re.search('[À-ỹ]',x):tag='vi'
        if not x or x.isnumeric():tag=last or tag
        if tag!=last:
            if last:yield last,' '.join(part)
            part=[];last=tag
        part.append(t)
    if last:yield last,' '.join(part)

def clean(source):
    lines=unicodedata.normalize('NFC',source).splitlines()
    skip=set(); changes=[]
    rows=[i for i,s in enumerate(lines) if '\t' in s.strip()]
    for a,b in zip(rows,rows[1:]):
        if b-a<=5 and all(x.strip() and not HEADER.match(x.strip()) for x in lines[a+1:b]):
            skip.update(range(a,b+1))
    skip.update(i for i in rows if lines[i].count('\t')>=2)
    if lines and lines[0].strip().casefold() in ('nội dung:','mục lục','contents'):
        skip.update(range(next((i for i,s in enumerate(lines[:20]) if HEADER.match(s.strip())),0)))
    out=[]; page=False
    for i,raw in enumerate(lines):
        s=raw.strip()
        if not s:
            out.append('');continue
        if re.match(r'^(?:trang|page)\s+\d+(?:\s*/\s*\d+)?(?:\s+https?://\S+)?$',s,re.I):
            page=True;changes.append((i+1,'Trang',s));continue
        header=page and len(s)<95 and (s==lines[0].strip() or s.endswith('Sưu Tầm'))
        page=False
        if i in skip or header or re.match(r'^Đ đ .*font',s) or re.match(r'^(?:!\[|<img\b|\[(?:image|hình|ảnh)|(?:figure|hình|ảnh|bảng)\s+\d+[.:]|={3}|\|.*\||Tài liệu tham khảo$)',s,re.I) or s.count('|')>=2 or sum(len(w)==1 for w in s.split())>=10:
            changes.append((i+1,'Bảng / tiêu đề / hình',s));continue
        before=s
        s=OTHER.sub(' ',URL.sub(' ',s))
        s=re.sub('[\U0001F000-\U0001FAFF\u2600-\u27ff\ufe0f\u200b\u200d]','',s)
        s=re.sub(r'^[-*•#]+\s+','',s)
        s=' '.join(s.split())
        for a,b in [('hứơng','hướng'),('tìa chính','tài chính'),('khả nưng','khả năng'),('PHần','Phần'),('tơí','tới'),('chân trọng','trân trọng')]:
            s=s.replace(a,b)
        s=re.sub(r'(?<=\d)%(?!\w)',' phần trăm',s)
        s=re.sub(r'(?<=\d)\s*VNĐ\b',' đồng',s)
        s=re.sub(r'\s+([.,!?;:])',r'\1',s)
        if guess(s) not in (None,'vi','en') or not re.search(r'[A-Za-zÀ-ỹ0-9]',s) or re.match(r'^(?:bonjour|hola|buenos días|guten (?:tag|morgen|abend)|merci beaucoup)\b',s,re.I):
            changes.append((i+1,'Ngôn ngữ / ký hiệu',before));continue
        if s!=before:changes.append((i+1,'Chỉnh',before+' → '+s))
        if HEADER.match(s) or s.endswith('Sưu Tầm') or (len(s.split())<=12 and s.endswith(':')):
            out.extend(['',s,''])
        else:
            if out and out[-1] and (raw.lstrip().startswith(('- ','• ')) or re.search(r'[.!?…][”"]?$',out[-1]) or (len(out[-1].split())<14 and s[0].isupper())):
                out.append('')
            if out and out[-1]:
                changes.append((i+1,"Nối dòng",s))
                out[-1]+=" "+s
            else:out.append(s)
    return re.sub(r'\n{2,}','\n\n','\n'.join(out)).strip(),changes

def split(source,smart=True):
    from .book27 import split_text,boundary,validate_segments
    text,notes=clean(source) if smart else (source,[])
    rows=split_text(text)
    for row in rows:
        tags={lang for lang,_ in language_parts(row['text'])}
        row['lang']=next(iter(tags)) if len(tags)==1 else 'auto'
    validate_segments(rows)
    return rows,notes

ENGLISH=('Piper • en_US-lessac-medium','en-US-JennyNeural','en-US-GuyNeural')
from tts.pronunciation import FALLBACK
ENGLISH += (FALLBACK,)
def english_cfg(settings):
    from .book27 import cfg_for_voice
    voice=settings.get('english',ENGLISH[0])
    if voice not in ENGLISH:raise ValueError("Chọn lại giọng Anh.")
    return dict(native_en=settings.get("native_en",False),**cfg_for_voice(dict(settings,voice=voice,backend='Piper' if voice==ENGLISH[0] else 'Edge TTS',price=0,pitch=0,dict='')))

def generate_ordered(tasks,secret,job,stats,allowed,retry):
    from tts.voice_manager import generate
    from tts.tts_cache import valid, spoken
    from config.settings import DATA
    import wave,uuid
    groups={}
    for task in tasks:
        opts=task[2]
        groups.setdefault((opts['backend'],opts['voice']),[]).append(task)
    report=job.report
    done=0
    try:
        for (backend,voice),group in groups.items():
            job.check()
            job.report=lambda f,msg:report((done+f*len(group))/len(tasks),msg)
            if voice==ENGLISH[0]:
                from piper import PiperVoice
                from piper.config import SynthesisConfig
                model=DATA/'English'/'en_US-lessac-medium.onnx'
                engine=None
                for i,(path,text,opts) in enumerate(group):
                    job.check()
                    if not valid(path) or getattr(job,"regenerate",False):
                        if not model.is_file() or not model.with_suffix('.onnx.json').is_file():
                            raise ValueError("Thiếu Piper English. Chọn Cài giọng Anh hoặc chọn Edge TTS.")
                        if engine is None:engine=PiperVoice.load(str(model),use_cuda=False)
                        tmp=path.with_name(uuid.uuid4().hex+'.wav')
                        try:
                            with wave.open(str(tmp),'wb') as f:
                                engine.synthesize_wav(text,f,syn_config=SynthesisConfig(length_scale=1/opts['rate']))
                            job.check()
                            if not spoken(tmp,text):raise ValueError('Piper English: WAV lỗi')
                            tmp.replace(path);stats['generated']+=len(text)
                            if getattr(job,"created",None):job.created(path)
                        finally:tmp.unlink(missing_ok=True)
                    else:stats['cached']+=len(text)
                    job.report((i+1)/len(group),'Piper English')
                engine=None
            else:
                before=stats.get('generated',0)
                try:generate(group,secret,job,stats,allowed,retry)
                finally:
                    if backend in ("Azure","Google"):
                        stats["charges"]=stats.get("charges",0)+(stats.get("generated",0)-before)*getattr(job,"book_price",0)/1e6
                allowed-=stats.get('generated',0)-before
            done+=len(group)
        return [p for p,_,_ in tasks]
    finally:job.report=report

def guess(text):
    """Return a confident language only. Preserve ambiguous names and fragments."""
    if re.search('[đĐăĂơƠưƯạ-ỹ]',text):return 'vi'
    from .profiles28 import PROFILES
    words=re.findall(r'[^\W\d_]+',text.casefold())[:60]
    if len(words)<3:return None
    grams=[w[i:i+3] for token in words for w in [' '+token+' '] for i in range(len(w)-2)]
    if len(grams)<10:return None
    scores=sorted((sum(p.get(g,-13) for g in grams)/len(grams),lang) for lang,p in PROFILES.items())
    best,lang=scores[-1]
    return lang if best>-10 and best-scores[-2][0]>.56 else None

def require_english():
    from config.settings import DATA
    p=DATA/"English"/"en_US-lessac-medium.onnx"
    if not all(x.is_file() and x.stat().st_size for x in (p,p.with_suffix(".onnx.json"))):
        raise ValueError("Thiếu Piper English. Chọn Cài giọng Anh hoặc chọn Edge TTS.")
