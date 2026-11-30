import json, os, shutil, subprocess
from PIL import Image
d=json.load(open('raw2/man.json'));man=d['man'];M=d['marks'];N=d['nf']
caps={n:Image.open(f'cap/{n}.png').convert('RGBA') for n in ['c_open','c_booth','c_seat','c_watch','c_dash','c_replay','c_end']}
# caption windows in recorded-frame index
win=[('c_open',0,M['fly']+8),('c_booth',M['fly']+8,M['zoomout']),('c_seat',M['zoomout'],M['seat']+6),('c_watch',M['seat']+6,M['dash']+6),('c_dash',M['dash']+6,M['replay']),('c_replay',M['replay'],N)]
def capfor(i):
    for n,a,b in win:
        if a<=i<b: return n,a,b
    return None,0,0
out='out_fr2'; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
cache={}
def load(f):
    if f not in cache:
        if len(cache)>40: cache.clear()
        cache[f]=Image.open(f).convert('RGB')
    return cache[f]
frames=[]
for it in man:
    if 'f' in it: frames += [('f',it['f'],None)]*it.get('n',1)
    else:
        for j in range(it['n']): frames.append(('x',(it['xa'],it['xb']),(j+1)/(it['n']+1)))
assert len(frames)==N,(len(frames),N)
FADE=9
k=0
for i,(t,f,a) in enumerate(frames):
    base=load(f) if t=='f' else Image.blend(load(f[0]),load(f[1]),a*a*(3-2*a))
    im=base.convert('RGBA'); n,s,e=capfor(i)
    if n:
        al=min(1,(i-s+1)/FADE, (e-i)/FADE if n=='c_open' else 1)
        if n!='c_open' and i-s<FADE and capfor(s-1)[0] not in (None,'c_open'): al=1  # band to band: swap text only
        c=caps[n]
        if n!='c_open' and capfor(s-1)[0] not in (None,'c_open') and i-s<FADE:
            # crossfade between previous and new band
            a2=min(1,(i-s+1)/FADE); pc=caps[capfor(s-1)[0]].copy(); pc.putalpha(pc.getchannel('A').point(lambda v:int(v*(1-a2)))); c2=c.copy(); c2.putalpha(c.getchannel('A').point(lambda v:int(v*a2)));
            bg=Image.new('RGBA',im.size,(0,0,0,0)); bg.alpha_composite(pc); bg.alpha_composite(c2); im.alpha_composite(bg)
        else:
            if al<1: c=c.copy(); c.putalpha(c.getchannel('A').point(lambda v:int(v*al)))
            im.alpha_composite(c)
    im.convert('RGB').save(f'{out}/{k:05d}.jpg',quality=93); k+=1
last=Image.open(f'{out}/{k-1:05d}.jpg').convert('RGBA'); end=caps['c_end']
for j in range(108):
    a=min(1,(j+1)/12); e=end.copy(); e.putalpha(end.getchannel('A').point(lambda v:int(v*a))); im=last.copy(); im.alpha_composite(e); im.convert('RGB').save(f'{out}/{k:05d}.jpg',quality=93); k+=1
print('frames',k,k/30)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{out}/%05d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-movflags','+faststart','promo_still_following_v3_1080x1350.mp4'],check=True)
