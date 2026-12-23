"""Shared OCR cleanup for new jobs. Retain raw rows for reversible review."""
import re
from difflib import SequenceMatcher
from . import cleaning302 as c
from .smart_cleanup import prepare, fix_vi, SHORT, conflict
from .proof import bare, words
from .finishing import same_dialogue, stray_digit, clarity, GUARD
from .transcript_cleanup import symbol_noise, repeated

# Use phrase boundaries. Do not globally replace valid words like mắt, hơi, ngòi.
PAIRS = """
đõ ra ngoòi=đã ra ngoài
đêm qua đỏ làm=đêm qua đã làm
đêm qua độ làm=đêm qua đã làm
đêm quơ đỡ làm=đêm qua đã làm
hoỏng loạn=hoảng loạn
mặt đõ bị=mặt đã bị
coo quý=cao quý
khở năng cao=khả năng cao
sứ thân song sinh=sứ thần song sinh
sao người lại chùi=sao ngươi lại chùi
chùi tay hỏ=chùi tay hả
dùng chỉ tiết=dùng chi tiết
ro vậy=ra vậy
nuôi nắng mình=nuôi nấng mình
tôn tuy với=tận tụy với
loại tiền dược=loại tiên dược
mình do ước=mình ao ước
ao ước bạo lâu=ao ước bao lâu
đã năm trong tay=đã nằm trong tay
nhưng ơi cũng=nhưng ai cũng
có ph ái, th hay=có phải thái giám hay
tróo cón mũi=tráo cán mũi
trúo cún mũi=tráo cán mũi
chúc có ai đó tráo=chắc có ai đó tráo
mũi tên của tơ=mũi tên của ta
chính là: chuyện=chính là chuyện
đại nhân mong mọng che mặt=đại nhân mang mạng che mặt
lần này to có=lần này ta có
kia rồi mò=kia rồi mà
ra ngoòi=ra ngoài
nhưng ơi cũng=nhưng ai cũng
đều đỡ là=đều đã là
vò nhận=và nhận
tên mới lò=tên mới là
đồi xử=đối xử
chuyện lò=chuyện là
nhưnggmùà=nhưng mà
xinh đế? đó=xinh đẹp đó
nếu mù vị=nếu mà vị
sẹo bóng=sẹo bỏng
huỷ mắt dung nhơn=huỷ mất dung nhan
huỷ mốt dung nhan=huỷ mất dung nhan
huỷ môt dung nhan=huỷ mất dung nhan
mặt đỡ bị=mặt đã bị
tự nhôt=tự nhốt
khôi ngưu hoàng=khối ngưu hoàng
vò người còn lại=và người còn lại
đã có hơi người=đã có hai người
có hơi người có chữ=có hai người có chữ
nghe không hỏ=nghe không hả
đó. lại không=đó lại không
tìm kiềm=tìm kiếm
ngòi ấy=ngài ấy
ngòi ây=ngài ấy
ngài ây=ngài ấy
trồn đi=trốn đi
phụ thôn=phụ thân
đỡ lệnh=đã lệnh
bạn nãy=ban nãy
bạn nõy=ban nãy
bà nõy=ban nãy
bà nãy=ban nãy
đám nhiệm=đảm nhiệm
đảm nhiệm với trò=đảm nhiệm vai trò
vơi trò=vai trò
chón việc=chán việc
gió mò=giá mà
gió mà người=giá mà người
đoón=đoán
ông †ø=ông ta
ông †q=ông ta
xảy rơ=xảy ra
yến tiệc mò=yến tiệc mà
nhỏm nhí=nhảm nhí
nham nhí=nhảm nhí
nghĩa lò=nghĩa là
đó lò=đó là
quơn trọng=quan trọng
mốt công=mất công
xuông=xuống
mắt thăng bằng=mất thăng bằng
bí một=bí mật
sao thê=sao thế
boo giờ=bao giờ
thói giám=thái giám
thói gióm=thái giám
thới gióm=thái giám
tốt cỏ những=tất cả những
mắt tích=mất tích
hoàng đề=hoàng đế
có khỏ năng=có khả năng
có khó năng=có khả năng
phôn biệt=phân biệt
quan sót=quan sát
nuôi nâng=nuôi nấng
tìm thây=tìm thấy
giám sót=giám sát
rắc rồi=rắc rối
tắt nhiên=tất nhiên
tốt nhiên=tất nhiên
biêt=biết
cuôi cùng=cuối cùng
đợi nhân=đại nhân
ngôc=ngốc
ơn toàn=an toàn
bắt cứ=bất cứ
ngời nhâm thị=ngài Nhâm Thị
ngòi nhâm thị=ngài Nhâm Thị
hạnh phúc quá đổi=hạnh phúc quá đỗi
hạnh phúc quá đôi=hạnh phúc quá đỗi
khiên ngươi chờ=khiến ngươi chờ
khiển ngươi chờ=khiến ngươi chờ
không phơi chuyện=không phải chuyện
đã hơi giờ=đã hai giờ
thoang thoóng=thoang thoảng
hoang thoóng=thoang thoảng
thoơøng thoảng=thoang thoảng
hoang thoảng=thoang thoảng
ngời ấy=ngài ấy
nghĩ mới thầy=nghĩ mới thấy
gì lò=gì là
đỡ vô thức=đã vô thức
một tiền nữ=một tiên nữ
chuyện muôn nói=chuyện muốn nói
diệt khẩu mốt=diệt khẩu mất
dược sư, to=dược sư, ta
xin ngòi=xin ngài
ngòi có=ngài có
vông=vâng
ngươi muôn=ngươi muốn
làm sao thẻ=làm sao thế
tự dưng lợi=tự dưng lại
vọt đi thê=vọt đi thế
thần đỏ hiểu=thần đã hiểu
thóc nước=thác nước
nhìn thầy mặt=nhìn thấy mặt
kẻ đỡ=kẻ đã
mò nè=mà nè
dòi dòng=dài dòng
mong súng=mang súng
ám sót=ám sát
tơ có nên=ta có nên
nhưng mò=nhưng mà
nhưng mù tiếc=nhưng mà tiếc
nhưng mờ thảm=nhưng mà thảm
đợi quan=đại quan
nỗ tì=nô tì
đóp lại=đáp lại
gì khóc=gì khác
thôn thiện=thân thiện
muôn tiết lộ=muốn tiết lộ
chẳng muôn=chẳng muốn
mây lời=mấy lời
vậy mò=vậy mà
lò từ y=là từ y
không có ơi=không có ai
ngoài rơ=ngoài ra
trên mưa=trận mưa
đêm qua đó làm=đêm qua đã làm
bị cuôn=bị cuốn
hoóng loạn=hoảng loạn
thơm gia=tham gia
thì tơ sẽ=thì ta sẽ
ngoạợi bào=ngoại bào
đây lò=đây là
là móu=là máu
thầy ơi quanh đây=thấy ai quanh đây
mặt đắt=mặt đất
tơ hiểu=ta hiểu
mảnh óo=mảnh áo
lò bùa=là bùa
kiểm tra tư trong=kiểm tra tư trang
giông với=giống với
nhầm lỗn=nhầm lẫn
không biết gì hến=không biết gì hết
không biết gì hề=không biết gì hết
được tìm thầy=được tìm thấy
mỏnh ngoại=mảnh ngoại
dại nhân=đại nhân
đại nhân nhà to=đại nhân nhà ta
có ơi đó=có ai đó
ông tơ là=ông ta là
ông !ơ là=ông ta là
hõy=hãy
mắc bây=mắc bẫy
chuyện quói=chuyện quái
ngòi đang=ngài đang
ngươi lò=ngươi là
chuyên đi săn=chuyến đi săn
trong đỡ bị=trong đã bị
hoỏ thương=hỏa thương
khó năng cao=khả năng cao
khỏ năng cao=khả năng cao
phương tôy=phương Tây
ngửi thầy=ngửi thấy
thuốc phóo=thuốc pháo
nhìn thầy loại=nhìn thấy loại
diềm tiêu=diêm tiêu
toỏ ra=tỏa ra
mùi thôi=mùi thối
trứng thôi=trứng thối
chỉ lò=chỉ là
bỗng dưng biến mắt=bỗng dưng biến mất
bỗng dưng biến mối=bỗng dưng biến mất
bỗng dưng biến môi=bỗng dưng biến mất
mỏnh vỏi=mảnh vải
đưa tơ đến=đưa ta đến
thuộc họ không=thuộc hạ không
tơ xin lỗi=ta xin lỗi
đong được=đang được
dã rõ=đã rõ
mọng che mốt=mạng che mặt
mong mạng che mặt=mang mạng che mặt
lúc bạn ngày=lúc ban ngày
tuyên bồ=tuyên bố
nhận thầy=nhận thấy
biến mốt=biến mất
mệt mỗi=mệt mỏi
thấy mặt ngòi=thay mặt ngài
địa vi=địa vị
quan tôm=quan tâm
còn dời lắm=còn dài lắm
khổng có=không có
đôi với=đối với
thói hậu=thái hậu
thái hậu quá cô=thái hậu quá cố
rô† hợp=rất hợp
tòi sản=tài sản
còng nhiều=càng nhiều
nhân tô=nhân tố
gió trị=giá trị
càng tôt=càng tốt
dư ôm=dư âm
giông hệt=giống hệt
phản chiều trong=phản chiếu trong
con gói=con gái
em gói=em gái
trồn được=trốn được
đơng bị=đang bị
chính lò=chính là
chính lồ=chính là
chính xóc=chính xác
ôm mưu=âm mưu
tơ đã khiến=ta đã khiến
tơ đỡ khiến=ta đã khiến
nuôi nông mình=nuôi nấng mình
tận tuy=tận tụy
thiên họ=thiên hạ
ngòi không thể=ngài không thể
ngời không thể=ngài không thể
vì ngòi=vì ngài
"""
FIXES=dict(x.split('=') for x in PAIRS.strip().splitlines())
PAT=re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(FIXES,key=len,reverse=True)))+r')(?!\w)',re.I)
LINK=re.compile(r'(?i)(?:https?://|www\.|bi[†t]\.ly/|tinyurl\.com/|t\.me/)\S+')
VI=re.compile('[ạảấầẩẫậắằẳẵặẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹđ]',re.I)


def fix(text, merge):
    text=text.replace('†hoang','thoang')
    text=re.sub(r'^\.(?=[A-ZĐ])','',text)
    text=re.sub(r'^([Hh])(?:a|o|ỏ)\? Thôi, sao cũng được',r'\1ả? Thôi, sao cũng được',text)
    text=re.sub(r'(?i)nhưng mù(?=\.\.)','nhưng mà',text)
    for _ in range(2):
        text=PAT.sub(lambda m:c.case_like(m[0],FIXES[m[0].casefold()]),text)
    text=re.sub(r'(?i)†(?=[a-zà-ỹ])','t',text)
    text=re.sub(r'(?i)(?<=[a-zà-ỹ])ø','o',text)
    return fix_vi(text,merge)


def noise_reason(t, exact, aggressive, vi):
    if t in exact or LINK.fullmatch(t):
        return 'Lọc chính xác / liên kết'
    if t in ('…','...') or re.fullmatch(r'\d+(?:[.,]\d+)?%',t):
        return ''
    if re.fullmatch(r'[\s"\-]*\d+[.]*',t):
        return 'Chỉ có số'
    from .vietcheck import noisy
    if noisy(t) or (vi and re.search(r'(?i)eyanma|cyanma[a-z]*lowb|cyant[a-z]*lowb',t)):
        return 'Chuỗi chữ OCR hỏng'
    if symbol_noise(t):
        return 'Nhiễu ký hiệu'
    w=words(t)
    if len(w)>=3 and sum(len(x)==1 for x in w)>=.75*len(w) and not set(w)&SHORT:
        return 'Ký tự rời'
    if vi and re.fullmatch(r'(?i)[„“]IV VÀ|Ni s',t):
        return 'Mảnh OCR'
    if vi and (re.fullmatch(r'(?i)[b-df-hj-np-tv-xz]|<S|OOO|[=\sÐ§]+',t) or
               re.fullmatch(r'[-_]+[A-ZÁ]',t)):
        return 'Mảnh OCR'
    if any(x in t.casefold() for x in aggressive) and len(t.split())==1:
        return 'Mẫu lọc nhiễu'
    return ''


def similar(a,b,ranked):
    x,y=a['text'],b['text']
    if a['speaker']!=b['speaker'] or b['start']-a['start']>5 or max(len(x),len(y))>1500:
        return False
    if stray_digit(x,y) or stray_digit(y,x):
        return True
    if conflict(x,y) or c.risk(x,y):
        return False
    u,v=words(x),words(y)
    if u==v and x.endswith('?')!=y.endswith('?'):return False
    if len(u)==len(v)==2 and x==y and a['end']==b['start'] and (len(x)>8 or
            (a['original']!=b['original'] if 'original' in a and 'original' in b else False)):
        return True
    if min(len(u),len(v))<3 or not u or not v:
        return False
    if u==v:return True
    if not ranked:
        return repeated(a,b)
    if u==v[:len(u)] or v==u[:len(v)] or u==v[-len(u):] or v==u[-len(v):]:
        return False
    if [z for z in u if z in GUARD]!=[z for z in v if z in GUARD]:
        return False
    if not (VI.search(x) or VI.search(y)) and bare(x)!=bare(y):
        return False
    if len(u)==len(v):
        for left,right in zip(x.split(),y.split()):
            if left!=right and left.istitle() and right.istitle() and bare(left)!=bare(right):
                return False
    ratio=SequenceMatcher(None,x.casefold(),y.casefold(),autojunk=False).ratio()
    if ratio<.7:return False
    return repeated(a,b) or (ranked and same_dialogue(x,y))


def restore(ds,cfg,merge,noise,job):
    rows=[d['best'] or d['group'][0] for d in ds]
    vi=any(VI.search(r['text']) for r in rows)
    from .proof import MODELS
    ranked=(MODELS/'viet_rank.json').is_file()
    prepared,reasons=prepare(rows,merge) if ranked and vi else (rows,{})
    exact,aggressive=cfg.get('filters314',[[],[]])
    exact=set(exact)
    protected=cfg['protect']
    palace=sum(bool(re.search(r'(?i)nhâm thị|miêu miêu|ngọc diệp',r['text'])) for r in rows)>=3
    out=[]
    group3110=cfg.get('pairs317') and cfg.get('group3110')
    marks={}
    if group3110:
        from . import duplicates3110 as dup
        marks=dup.recurring(rows) if noise else {}
    for i,d in enumerate(ds):
        if job and i%100==0:job.check()
        r=d['best']
        if not r:
            out.append(d)
            continue
        t=r['text']
        locked=bool(d.get('review315') or r.get('anchor') or r.get('bo_locked') or c.FOREIGN.search(t) or c.match_protected(t,protected))
        d['locked314']=locked
        if locked:
            out.append(d)
            continue
        if noise and (re.fullmatch(r'(?i)(?:\d+\s+[a-zà-ỹ]{1,3}|[a-zà-ỹ]{1,3}\s+\d+)',t) or
                      re.search(r'(?i)\b\d+[a-z]\b',t)):
            d['flags'].append('OCR • Kiểm tra số lẫn chữ')
        reason=noise_reason(t,exact,aggressive,vi) if noise else ''
        if marks.get(i)=='ad':
            reason=reason or 'Quảng cáo lặp ở nhiều cảnh'
        elif i in marks:
            d['flags'].append(dup.REPEATED if marks[i]=='title' else dup.ADVERT)
        candidate=prepared[i]['text']
        if noise and '\n' not in t and t not in ('…','...'):
            from .noise import strip_noise
            stripped=strip_noise(t,vi=False)
            if not stripped:
                reason='Liên kết / ký hiệu'
            elif stripped!=t:
                candidate=stripped
                d['codes'].append('Bỏ liên kết, giữ thoại')
                r=dict(r,text=stripped)
                d.update(best=r,apply=True,proposed=stripped,suggestion='')
                t=stripped
        if not candidate and noise and not (set(words(t)) & SHORT) and (reasons.get(i,'').startswith(('Dòng giữa','Chuỗi OCR','Ba chuỗi')) or
                (len(words(t))>=3 and not re.search(r'\d+[%:.,]\d*',t) and len(max(words(t),key=len))<=3)):
            reason=reasons.get(i,'Nhiễu OCR')
        if reason:
            d.update(best=None,apply=True,proposed=None,suggestion='')
            d['codes'].append(reason)
            out.append(d)
            continue
        if not candidate and noise:
            d['flags'].append('OCR • Xem lại mảnh nghi nhiễu')
        if vi and '\n' not in t and '://' not in t and (VI.search(t) or any(w in ('thê','tôt','vông','quó','phỏi','ngôc') for w in words(t))):
            initial=candidate or t
            if palace:
                initial=re.sub(r'(?i)\bngòi lỗ viên\b','Ngài Lô Viên',initial)
                initial=re.sub(r'(?i)\b[mM][õũ] gi[ao]\b','Mã gia',initial)
                initial=re.sub(r'(?i)\bnhôm thị\b','Nhâm Thị',initial)
                initial=re.sub(r'(?i)\bmõ thiểm\b','Mã Thiểm',initial)
            new=fix(initial,merge)
            if not noise and t in exact:
                new=t
            new=re.sub(r'(?<!\.)\.\.$','...',new)
            new=re.sub(r'(?i)\b(là gì|vậy nữa|là sao) g\?$',r'\1 ạ?',new)
            new=re.sub(r'(?i)\b(ngài|nhâm thị) lò(?=\s|[.,])',r'\1 là',new)
            if new and new!=t and (not c.risk(t,new) or
                    (re.search(r'(?i)\bkhổng có\b',t) and not c.risk(re.sub(r'(?i)\bkhổng có\b','không có',t),new))):
                d['codes'].append('Sửa OCR theo cụm từ')
                r=dict(r,text=new)
                d.update(best=r,apply=True,proposed=new,suggestion='')
        prev=out[-1] if out else None
        if merge and not group3110 and prev and prev['best'] and not prev.get('locked314'):
            a=prev['best']
            if (similar(a,r,ranked) and
                    (prev['first314'] is a or similar(prev['first314'],r,ranked))):
                def score(x):
                    return (clarity(x,x['text']) if ranked else x.get('confidence',1), x.get('confidence',1),len(x['text']))
                winner=r if stray_digit(a['text'],r['text']) or (not stray_digit(r['text'],a['text']) and score(r)>score(a)) else a
                best=dict(a,text=winner['text'],confidence=winner.get('confidence',1),end=max(a['end'],r['end']),status='ocr')
                best.pop('pace',None)
                prev['group'].extend(d['group'])
                prev.update(best=best,apply=True,proposed=best['text'],suggestion='')
                prev['codes']=list(dict.fromkeys(prev['codes']+d['codes']+['Gộp OCR • giữ mốc đầu']))
                prev['flags']=list(dict.fromkeys(prev['flags']+d['flags']))
                continue
        d['first314']=r
        out.append(d)
    if merge and group3110:
        out=dup.consolidate(out, ranked, job, similar)
    elif merge and cfg.get("pairs317"):
        from .duplicates317 import consolidate
        out=consolidate(out, ranked, job)
    for d in out:
        d.pop('first314',None)
        d.pop('locked314',None)
    return out
