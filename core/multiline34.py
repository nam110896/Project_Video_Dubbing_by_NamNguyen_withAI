"""Line geometry for the Vietnamese multi-frame reader."""
import cv2
import numpy as np


def center(box):
    return (box[1]+box[3])/2


def same_band(a,b):
    return abs(center(a)-center(b)) < .48*max(a[3]-a[1],b[3]-b[1])


def layout(part, detected, isolated):
    # Use agreement where possible, retain a second baseline from either detector.
    boxes = list(isolated)
    for a in sorted(detected,key=lambda b:b[0]-b[2]):
        if any(same_band(a,b) for b in boxes):
            continue
        if boxes and not any(
            .44 <= (a[3]-a[1])/max(1,b[3]-b[1]) <= 2.1
            and abs(center(a)-center(b)) <= 1.85*max(a[3]-a[1],b[3]-b[1])
            and min(a[2],b[2])>max(a[0],b[0]) for b in boxes):
            continue
        boxes.append(a)
    boxes.sort(key=center)
    if len(boxes)==1:
        # The detector may have returned a single block. Require separated
        # rows of letter-sized strokes, not just isolated Vietnamese accents.
        x,y,r,b=boxes[0]
        patch=part[y:b,x:r]
        ink=cv2.min(patch[:,:,1],patch[:,:,2])
        mask=(ink>150)&(cv2.subtract(ink,cv2.erode(ink,np.ones((7,7),np.uint8)))>55)
        counts=mask.sum(axis=1)
        active=np.flatnonzero(counts>=max(4,counts.max()*.14))
        bands=[s for s in np.split(active,np.where(np.diff(active)>2)[0]+1) if len(s)>=8]
        if 2<=len(bands)<=3 and min(map(len,bands))>=.5*max(map(len,bands)):
            boxes=[(x,max(y,y+int(s[0])-4),r,min(b,y+int(s[-1])+5)) for s in bands]
    # Crop overlapping padded boxes at the valley between adjacent rows.
    out=boxes[:3]
    for i in range(1,len(out)):
        a,b=out[i-1],out[i]
        if a[3]<=b[1]:
            continue
        low=max(b[1],int(center(a))+3)
        high=min(a[3],int(center(b))-3)
        if high<=low:
            continue
        strip=part[low:high,min(a[0],b[0]):max(a[2],b[2])]
        count=(cv2.min(strip[:,:,1],strip[:,:,2])>155).sum(axis=1)
        cut=low+int(np.argmin(count+.01*np.abs(np.arange(len(count))-len(count)/2)))
        out[i-1]=(*a[:3],min(a[3],cut+1))
        out[i]=(b[0],max(b[1],cut-1),*b[2:])
    return out


def fragment(short,long):
    a,b=short.casefold().split(),long.casefold().split()
    return len(a)>=2 and len(b)>len(a) and (a==b[:len(a)] or a==b[-len(a):])
