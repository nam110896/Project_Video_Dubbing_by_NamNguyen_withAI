"""Offline transcript adapters. Original bytes are archived separately by the editor."""
import re, html, json, time
from pathlib import Path
from .subtitle_manager import cue, seconds, validate, read_txt, read_srt, atomic, transcript_txt
from config.settings import digest

YT=re.compile(r'^\s*\[?((?:\d+:)?\d+:\d{2})\]?\s*(.*)$')
MARK=re.compile(r'\[(?:âm nhạc|music|laughter|applause|tiếng cười|vỗ tay)\]',re.I)
CLOCK=r'(?:\d+:)?\d{2}:\d{2}[.,]\d{3}'
def clean_caption(s):
    return ' '.join(MARK.sub(' ',html.unescape(re.sub(r'<[^>]*>','',s))).split())

def youtube(text,duration):
    points=[]
    for raw in text.splitlines():
        line=raw.strip()
        if not line or re.match(r'^(?:chapter\s+\d+\s*:|sync to video time$|transcript$|search in video$)',line,re.I):continue
        match=YT.match(line)
        if match:
            ts,body=match.groups()
            h,m,s=map(int,('0:'+ts if ts.count(':')==1 else ts).split(':'))
            if s>=60 or (ts.count(':')==2 and m>=60):raise ValueError(ts)
            t=h*3600+m*60+s
            if points and t<=points[-1][0]:raise ValueError('Kiểm tra thứ tự mốc '+ts)
            units=[str(v)+r'\s*'+u+('s' if v!=1 else '') for v,u in [(h,'hour'),(m,'minute'),(s,'second')] if v]
            body=re.sub('^'+r'\s*,?\s*'.join(units or [r'0\s*seconds?']),'',body,flags=re.I)
            points.append([t,body])
        elif points:points[-1][1]+=' '+line
    rows=[]
    for i,(t,body) in enumerate(points):
        body=clean_caption(body)
        if not body:continue
        end=points[i+1][0] if i+1<len(points) else (min(duration,t+max(2,len(body.split())*.4)) if duration>t else t+max(2,len(body.split())*.4))
        rows.append(cue(t,end,body))
    return rows

def vtt(text):
    rows=[]
    def sec(t):return seconds(('00:' if t.count(':')==1 else '')+t)
    for block in re.split(r'\n[ \t]*\n',text.strip()):
        if block.startswith(('NOTE ','STYLE','REGION')):continue
        if '-->' not in block:continue
        m=re.search(r'^\s*('+CLOCK+r')\s*-->\s*('+CLOCK+r')[^\n]*\n',block,re.M)
        if not m:raise ValueError('VTT • '+block[:70])
        body=clean_caption(block[m.end():])
        if body:rows.append(cue(sec(m[1]),sec(m[2]),body))
    return rows

def _blocks(text):
    from .subtitle_manager import parse_blocks, extract_roles
    if text.startswith('WEBVTT'):
        raise ValueError('Chọn WebVTT cho tệp này.')
    return extract_roles(parse_blocks(text, strict=True))


def _inline(text, original):
    from .no_ids import update
    if re.search(r'-->.*\|\s*Vai [ABC]\s*\|\s*(GIU|XEM|BO)\s*\|',text,re.I):
        raise ValueError('Chọn VietCheck cho kết quả AI.')
    if '-->' not in text:
        raise ValueError('Cần mốc bắt đầu --> kết thúc | lời thoại.')
    return update(text, original)


def _plain(text, original):
    from .no_ids import update
    if any(re.match(r'^\[?\d+:\d{2}\]?(?:\s|$)',line.strip()) for line in text.splitlines()):
        raise ValueError('Có mốc thời gian. Chọn YouTube để nhập.')
    if '-->' in text or any(re.match(r'^(?:WEBVTT|VIETCHECK-|BO\s*\||V6\s*\||\d+\s*\|)', line.strip(), re.I)
                            for line in text.splitlines()):
        raise ValueError('Chọn đúng loại phụ đề có mốc hoặc kết quả VietCheck có ID.')
    return update(text, original)


def _web(text):
    if not text.startswith('WEBVTT') and not re.search(r'^'+CLOCK.replace('[.,]',r'\.')+r'\s*-->\s*'+CLOCK, text, re.M):
        raise ValueError('Cần WebVTT có mốc thời gian.')
    return vtt(text)


def _youtube(text, duration):
    if '-->' in text or text.startswith('WEBVTT') or not any(YT.match(line) for line in text.splitlines()):
        raise ValueError('YouTube cần mốc như 0:12 trước lời thoại.')
    return youtube(text, duration)


def parse(text,duration,path=None,original=None,*,mode=None):
    text=text.lstrip('\ufeff').replace('\r\n','\n').replace('\r','\n').strip()
    if not text:
        raise ValueError('Chưa có nội dung để nhập.')
    # Automatic detection is reserved for older callers. The editor always sends a mode.
    if mode is None:
        ext=Path(path).suffix.lower() if path else ''
        if text.startswith('WEBVTT') or ext=='.vtt':
            mode='vtt'
        elif '-->' in text:
            mode='inline' if any('|' in l and '-->' in l for l in text.splitlines()) else ('srt' if ext=='.srt' else 'txt')
        elif any(YT.match(l) for l in text.splitlines()):
            mode='youtube'
        else:
            from .no_ids import update
            return finish(update(text,original or []),duration,'VietDub')
    readers={
        'srt': ('SRT', lambda: _blocks(text)),
        'txt': ('TXT', lambda: _blocks(text)),
        'vtt': ('WebVTT', lambda: _web(text)),
        'youtube': ('YouTube', lambda: _youtube(text,duration)),
        'inline': ('VietDub', lambda: _inline(text,original or [])),
        'plain': ('VietDub', lambda: _plain(text,original or [])),
    }
    if mode not in readers:
        raise ValueError('Chọn loại transcript.')
    kind, reader = readers[mode]
    return finish(reader(), duration, kind)


def finish(rows,duration,kind):
    overlap=0
    for i,r in enumerate(rows):
        if i and rows[i-1]['start']>r['start']:raise ValueError('Timeline • '+str(i+1))
        if kind=='WebVTT' and i and rows[i-1]['end']>r['start']:
            prev=rows[i-1]
            overlap+=1
            if r['start']>prev['start']:prev['end']=r['start']
            else:r['confidence']=.5
            a,b=prev['text'].split(),r['text'].split()
            for n in range(min(len(a),len(b),40),2,-1):
                if a[-n:]==b[:n]:
                    r['confidence']=.5
                    if n<len(b):r['text']=' '.join(b[n:])
                    break
    check_duration(rows,duration,kind,overlap)
    return rows,kind,overlap

class OutsideVideo(ValueError):
    def __init__(self,rows,duration,kind,overlap,index):
        from .subtitle_manager import stamp
        self.rows,self.kind,self.overlap=rows,kind,overlap
        self.index=index
        self.end=max(r["end"] for r in rows)
        super().__init__(f"Dòng {index+1} vượt video {stamp(duration)} • Transcript {stamp(self.end)}")


def check_duration(rows,duration,kind,overlap):
    import math
    if not math.isfinite(duration) or duration<=0:raise ValueError("Video duration is invalid")
    for i,r in enumerate(rows):
        if not (0<=r["start"]<r["end"] and math.isfinite(r["end"])):
            raise ValueError(f"Timeline • {i+1} • {r['start']} → {r['end']}")
    validate(rows,float("inf"))
    for i,r in enumerate(rows):
        if r["start"]>=duration or r["end"]>duration+.001:
            raise OutsideVideo(rows,duration,kind,overlap,i)
    validate(rows,duration)


def window(rows,duration,offset=0):
    """Create a separate clip timeline. Never mutate source rows."""
    import math
    if not math.isfinite(offset) or offset<0:raise ValueError("Invalid offset")
    result=[]
    trimmed=0
    for r in rows:
        a=round(r["start"]-offset,3)
        b=round(r["end"]-offset,3)
        start,end=max(0,a),min(round(duration,3),b)
        if start>=end:continue
        item=dict(r,start=start,end=end)
        if start!=a or end!=b:
            trimmed+=1
            item.update(confidence=min(.5,r.get("confidence",1)),status="ocr")
        if offset or start!=a or end!=b:
            for k in ("anchor","pace"):item.pop(k,None)
        result.append(item)
    if result:validate(result,duration)
    return result,trimmed


def issue(video,name,rows):
    def ep(x):
        m=re.search(r'(?i)(?<![a-z])(?:ep(?:isode)?|tập|tap|e)[ ._-]*(\d+)',Path(x).stem)
        return int(m[1]) if m else None
    a,b=ep(video),ep(name)
    if a is not None and b is not None and a!=b:return f'⚠ EP{a} ≠ EP{b}'
    if Path(video).stem.casefold() not in Path(name).stem.casefold():return '⚠ Tên khác / Different names'
    return '✓ '+str(len(rows))

def identity(rows):
    return digest([[round(float(r['start'])*1000),round(float(r['end'])*1000),r['speaker'],r['text']] for r in rows])

def directory(m):
    root=m.workspace.home/'Transcript'
    if root.is_symlink() or getattr(root,"is_junction",lambda:False)():raise ValueError('Invalid transcript directory')
    root.mkdir(exist_ok=True)
    return root

def archive(m,rows,tag):
    if rows:transcript_txt(directory(m)/(str(time.time_ns())+'_'+tag+'.txt'),rows)

def record(m,rows,name,kind,text,offset=0):
    root=directory(m)
    src=str(time.time_ns())+'_original'+(Path(name).suffix if Path(name).suffix.lower() in ('.vtt','.srt','.txt') else '.txt')
    atomic(root/src,text)
    transcript_txt(root/'original.txt',rows)
    if (root/'translation.json').is_file():(root/'translation.json').replace(root/(str(time.time_ns())+'_translation.json'))
    atomic(root/'source.json',json.dumps(dict(name=Path(name).name,kind=kind,raw=src,offset=offset),ensure_ascii=False))
    banner(m,rows)

def banner(m,rows):
    if not m.video:return
    video=Path(m.video['path']).name
    try:meta=json.loads((m.workspace.home/'Transcript/source.json').read_text('utf8'))
    except (ValueError,OSError):meta={}
    name=meta.get("name","OCR / Project") if isinstance(meta,dict) else "OCR / Project"
    if not isinstance(meta,dict):meta={}
    m.editor.source310.setText(video+'   |   '+name+'   •   '+meta.get('kind','')+'   '+(issue(video,name,rows) if meta else ''))
