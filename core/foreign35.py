"""Horizontal captions in English, Chinese, Japanese and Korean."""
import cv2
import numpy as np
import re
from .subtitle_processor import clean

def bands(part):
    gray=cv2.min(part[:,:,1],part[:,:,2])
    h,w=gray.shape
    dark=cv2.erode(gray,np.ones((9,9),np.uint8))
    ink=((gray>150)&(cv2.subtract(gray,dark)>55)).astype('uint8')
    n,ids,stats,_=cv2.connectedComponentsWithStats(ink)
    x,y,width,height,area=stats.T
    valid=(area>=3)&(height<min(150,h*.94))&(width<max(100,w*.15))
    valid[0]=False
    ink=valid.astype('uint8')[ids]
    counts=ink.sum(1)
    ys=np.flatnonzero(counts>=max(3,counts.max()*.085))
    rows=[]
    for group in np.split(ys,np.where(np.diff(ys)>3)[0]+1):
        if len(group)<8:continue
        a,b=int(group[0]),int(group[-1])+1
        size=b-a
        if size>140:continue
        xs=np.flatnonzero(ink[a:b].sum(0))
        spans=np.split(xs,np.where(np.diff(xs)>size*1.5)[0]+1)
        for span in sorted(spans,key=len,reverse=True):
            if len(span)<.6*size:continue
            l,r=int(span[0]),int(span[-1])+1
            if not .05<ink[a:b,l:r].mean()<.76:continue
            rows.append((a,b,l,r))
            break
    if not 2<=len(rows)<=3:return []
    heights=[b-a for a,b,l,r in rows]
    if min(heights)<.46*max(heights):return []
    if any(s[0]-p[1]>1.6*max(heights) for p,s in zip(rows,rows[1:])):return []
    out=[]
    for i,(a,b,l,r) in enumerate(rows):
        pad=max(3,(b-a)//4)
        top=max(0,a-pad,(rows[i-1][1]+a)//2 if i else 0)
        end=min(h,b+pad,(b+rows[i+1][0]+1)//2 if i+1<len(rows) else h)
        out.append((top,end,gray[top:end,max(0,l-pad):r+pad]))
    return out

def read_lines(engine,part,threshold):
    rows=bands(part)
    if not rows:return None
    import tesserocr
    import hashlib
    api=engine.tess
    fresh={}
    answers=[]
    api.SetPageSegMode(tesserocr.PSM.SINGLE_LINE)
    try:
        for top,end,patch in rows:
            key=(patch.shape,hashlib.blake2b(patch.tobytes(),digest_size=16).digest())
            best=engine.foreign_cache.get(key,("",0))
            if not best[0] or best[1]<threshold:
                for target in (42,64):
                    scale=min(4,target/len(patch))
                    img=cv2.resize(patch,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
                    if target==42:
                        img=cv2.threshold(img,0,255,cv2.THRESH_BINARY_INV|cv2.THRESH_OTSU)[1]
                    else:
                        img=255-img
                    img=cv2.copyMakeBorder(img,14,14,20,20,cv2.BORDER_CONSTANT,value=255)
                    api.SetImageBytes(img.tobytes(),img.shape[1],img.shape[0],1,img.shape[1])
                    t=clean(api.GetUTF8Text())
                    if engine.chinese or engine.lang=="jpn":
                        t=re.sub(r'(?<=[㐀-鿿ぁ-ヿ])\s+(?=[㐀-鿿ぁ-ヿ。、！？])','',t)
                    c=api.MeanTextConf()/100
                    if any(ch.isalnum() for ch in t) and c>best[1]:best=t,c
                    if best[1]>=threshold:break
            fresh[key]=best
            if best[0] and best[1]>=.18:answers.append(best)
    finally:
        api.SetPageSegMode(tesserocr.PSM.SINGLE_LINE if engine.chinese else tesserocr.PSM.SINGLE_BLOCK)
    engine.foreign_cache=fresh
    if not answers:return None
    engine.incomplete=len(answers)!=len(rows)
    score=min(c for t,c in answers)
    if engine.incomplete:score=min(score,.45,threshold*.8)
    return " ".join(t for t,c in answers),score,rows[-1][0]/len(part)
