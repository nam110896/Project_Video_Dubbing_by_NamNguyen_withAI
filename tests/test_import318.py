import pytest
from core import transcript310 as tr

timed="8\n00:00:01,000 --> 00:00:02,000\n[Vai B] Xin\nchào\n\n17\n00:00:03,000 --> 00:00:04,000\n[Vai C] Bye"


@pytest.mark.parametrize('mode',['txt','srt'])
def test_roles(mode):
    rows,kind,_=tr.parse(timed.replace('\n','\r\n'),5,mode=mode)
    assert kind==mode.upper()
    assert [(x['id'],x['speaker'],x['text'],x['start'],x['end']) for x in rows]==[(8,'B','Xin chào',1,2),(17,'C','Bye',3,4)]
    assert all(x['text']==x['original'] for x in rows)


@pytest.mark.parametrize('mode,text',[
 ('srt','0:12 hello'),('youtube',timed),('plain',timed),('inline',timed),
 ('plain','1 | sửa'),('plain','0:12 hello'),('srt',timed.replace('\n\n','\n')),
 ('vtt',timed),('txt',timed.replace('[Vai B]','[Vai F]')),('plain','chỉ một câu'),
 ('inline','00:00:01,000 --> 00:00:02,000 | Vai B | GIU | hello')])
def test_no_fallback(mode,text):
    old=tr.parse(timed,5,mode='srt')[0]
    with pytest.raises(ValueError):
        tr.parse(text,30,original=old,mode=mode)
    assert old[0]['text']=='Xin chào'


def test_patch_and_sources():
    old=tr.parse(timed,5,mode='srt')[0]
    for mode,text in [('plain','Hi\nBye'),('inline','00:00:01,000 --> 00:00:02,000 | Hi')]:
        rows=tr.parse(text,5,original=old,mode=mode)[0]
        assert rows==[dict(old[0],text='Hi',status='ocr'),dict(old[1],status='ocr') if mode=='plain' else old[1]]
    assert tr.parse('0:12 Hi\n0:14 Bye',20,mode='youtube')[0][0]['end']==14
    assert tr.parse('WEBVTT\n\n00:00.100 --> 00:02.000\nHi',5,mode='vtt')[0][0]['text']=='Hi'
    with pytest.raises(tr.OutsideVideo):
        tr.parse(timed,3,mode='srt')
