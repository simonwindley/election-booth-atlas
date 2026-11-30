import json, os, bisect, shutil, subprocess
from PIL import Image
d=json.load(open('raw/frames.json'));F=d['frames'];M=d['marks'];T=[f['t'] for f in F]
def src(t):
    i=bisect.bisect_right(T,t)-1; return F[max(i,0)]['fn']
FPS=30
segs=[ # (name, t0, t1, speed, caption)
 ('open', None, 2.6, 1, 'c_open'),
 ('fly', T[0], M['booths'], 1.0, 'c_booth'),
 ('booths', M['booths'], M['elec'], 1.35, 'c_booth'),
 ('elec', M['elec'], M['toSeat'], 1.3, 'c_seat'),
 ('seat', M['seat0'], M['toDash'], 1.3, 'c_watch'),
 ('dash', M['dash0'], M['replay'], 1.0, 'c_dash'),
 ('replay', M['replay'], M['end'], 1.5, 'c_replay'),
 ('end', None, 3.6, 1, 'c_end'),
]
caps={n:Image.open(f'cap/{n}.png').convert('RGBA') for n in ['c_open','c_booth','c_seat','c_watch','c_dash','c_replay','c_end']}
out='out_fr'; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
k=0; prev_cap=None; cap_start=0; last=None; tl=[]
for name,t0,t1,sp,cap in segs:
    n=round((t1 if t0 is None else (t1-t0)/sp)*FPS)
    tl.append((name,round(k/FPS,2),round((k+n)/FPS,2)))
    if cap!=prev_cap: cap_start=k; prev_cap=cap
    for j in range(n):
        if name=='open': base=Image.open(F[0]['fn']).convert('RGB')
        elif name=='end': base=last
        else: base=Image.open(src(t0+j/FPS*sp)).convert('RGB')
        if base.size!=(1080,1350): base=base.resize((1080,1350))
        im=base.copy().convert('RGBA')
        c=caps[cap]; a=min(1,(k-cap_start+1)/(0.3*FPS))
        if name=='open' and j>n-0.45*FPS: a=max(0,(n-j)/(0.45*FPS))
        if cap=='c_booth' and name=='booths': a=1
        if name=='end': a=min(1,(j+1)/(0.4*FPS))
        if a<1:
            c=c.copy(); al=c.getchannel('A').point(lambda v:int(v*a)); c.putalpha(al)
        im.alpha_composite(c)
        im=im.convert('RGB'); im.save(f'{out}/{k:05d}.jpg',quality=93)
        if name!='end': last=base
        k+=1
print(tl, k/FPS)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{out}/%05d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-movflags','+faststart','promo_still_following_1080x1350.mp4'],check=True)
