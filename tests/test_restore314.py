from core import cleaning302 as c
from core.subtitle_processor import cue
from copy import deepcopy
import pytest

def run(*texts,mode='balanced',**opts):
    rows=[dict(cue(i+12,i+13,x),id=i+1) for i,x in enumerate(texts)]
    before=deepcopy(rows)
    ds=c.analyze(rows,c.snapshot314(mode),**opts)
    assert before==rows==[r for d in ds for r in d['group']]
    return c.result(ds)

def test_first_time():
    got=run('I love3 you','I love you')
    assert len(got)==1 and got[0]['text']=='I love you'
    assert (got[0]['id'],got[0]['start'],got[0]['end'])==(1,12,14)

def test_variants():
    got=run('Không đời nào. Thật nham nhí.','Không đời nòo. Thật nhỏm nhí.')
    assert [x['text'] for x in got]==['Không đời nào. Thật nhảm nhí.']

def test_old_fixes():
    assert run('Gậu có biết bôy giờ là mấy giờ')[0]['text']=='Cậu có biết bây giờ là mấy giờ'
    assert run('Ngòi ấy đã ra ngoòi tìm kiềm.')[0]['text'].startswith('Ngài ấy')
    assert run('Em bị mắt tích.')[0]['text']=='Em bị mất tích.'

def test_noise():
    got=run('K','4 L L ˆ','36','a U I','1 2 3 d f r','https://example.org','Xin chào bit.ly/abc','Tôi đã về.')
    assert [r['text'] for r in got]==['Xin chào','Tôi đã về.']

def test_no_unwanted_edits():
    samples=['Ừ','Dạ','Em','Mẹ','13%','AI','OK','...','Một đôi mắt đẹp.','Tôi nhìn thầy giáo.','Khổng Tử','Lò sưởi','我爱你','Hello, welcome to the app!']
    assert [r['text'] for r in run(*samples)]==samples

@pytest.mark.parametrize('a,b',[('Ta không muốn đi.','Ta muốn đi.'),('Có 12 con mèo.','Có 13 con mèo.'),('Tôi có hai con.','Tôi có ba con.'),('Mình không biết','Mình không biết chuyện đó.'),('Tôi thích bạn.','Tôi ghét bạn.'),('Vâng!','Vâng!')])
def test_distinct(a,b):
    assert len(run(a,b))==2

def test_settings():
    assert len(run('123','Mừng con đã về','Mừng con đã về',mode='safe'))==3
    assert len(run('123','Mừng con đã về','Mừng con đã về',merge=False,noise=False))==3
    assert len(c.snapshot314()['pack']['rules'])>=1215

def test_roles_and_window():
    x=cue(1,2,'Mừng con đã về.')
    for y in [dict(x,start=6.1,end=7),dict(x,start=2,end=4,speaker='B'),dict(x,start=2,end=3,bo_locked=True)]:
        assert len(c.analyze([x,y],c.snapshot314()))==2
