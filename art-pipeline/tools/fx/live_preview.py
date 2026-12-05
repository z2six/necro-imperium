"""Looping GIF preview of a stage's live layers (fire patches, particles at their spec rates, glints, rain streaks, mist) over its backdrop, for Review Desk.
usage: live_preview.py <stage dir with fx/> <stem> <out.gif> [backdrop.png]"""
import json,sys,math,numpy as np;from PIL import Image
D=sys.argv[1];stem=sys.argv[2]
bg=np.array(Image.open(sys.argv[4] if len(sys.argv)>4 else f'{D}/fg/drawn/final.png').convert('RGB'))
J=json.load(open(f'{D}/fx/fire/{stem}.fire.json'))['patches'];S={p['id']:np.array(Image.open(f'{D}/fx/fire/'+p['col'])) for p in J}
EA=json.load(open(f'{D}/fx/particles/{stem}.particles.json'))['emitters'];E=[e for e in EA if 'x' in e];GE=[e for e in EA if e['kind']=='glint'];GL=[]
import os;gp=f"{D}/fx/particles/{stem}_glints.png";gl=np.array(Image.open(gp)) if os.path.exists(gp) else np.zeros((480,1040),np.uint8);gm=(gl[...,-1] if gl.ndim==3 else gl)>0;gy,gx=np.nonzero(gm)
MJ=None
if os.path.exists(f'{D}/fx/mist/{stem}.mist.json'):
  MJ=json.load(open(f'{D}/fx/mist/{stem}.mist.json'));mm=np.array(Image.open(f'{D}/fx/mist/'+MJ['mask']).convert('L')).astype(float)/255
  SP=[np.array(Image.open(f'{D}/fx/mist/'+s_['file']).convert('RGBA')).astype(float) for s_ in MJ['sprites']];mr=np.random.default_rng(3);W_=[]
  bx0,by0,bx1,by1=MJ['box']
  for b in MJ['bands']:
    for _ in range(b['count']): W_.append([int(mr.integers(len(SP))),int(mr.integers(*b['y'])),bx0+mr.random()*(bx1-bx0),mr.uniform(*b['speed'])*(1 if mr.random()<.5 else -1),b['alpha']])
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
rng=np.random.default_rng(1);dt=0.1;parts=[]
def ramp(r,t):
  c,a=hx(r[0][1]),r[0][2]
  for s in r:
    if t>=s[0]: c,a=hx(s[1]),s[2]
  return c,a
frames=[]
for f in range(-200,60):
  for e in E:
    for _ in range(rng.poisson(e['rate']*dt)):
      parts.append(dict(x=e['x']+rng.random()*e['w'],y=e['y']+rng.random()*e['h'],vx=rng.uniform(*e['vx']),vy=rng.uniform(*e['vy']),g=e['gravity'],L=rng.uniform(*e['life']),t=0.,r=e['ramp'],s=e['size'],ph=rng.random()*6.3,sw=e['sway'],st=e.get('streak',0)))
  for p in parts:
    p['t']+=dt;p['vy']+=p['g']*dt;p['x']+=p['vx']*dt+p['sw'][0]*np.cos(p['ph']+p['t']*p['sw'][1]*6.28)*dt*3;p['y']+=p['vy']*dt
  parts=[p for p in parts if p['t']<p['L'] and p['y']<482]
  if f<0: continue
  im=bg.astype(float)
  for q in J:
    k=f%q['frames'];w=q['w'];c=S[q['id']][:,k*w:(k+1)*w];a=c[...,3:]>0
    sl=(slice(q['y'],q['y']+q['h']),slice(q['x'],q['x']+w));im[sl]=np.where(a,c[...,:3],im[sl])
  if MJ:
    for w in W_:
      sp=SP[w[0]];h,wd=sp.shape[:2];x=int(bx0+((w[2]+w[3]*f*0.1-bx0)%(bx1-bx0)));y=w[1]-h//2
      for j in range(h):
        for i in range(wd):
          X,Y=x+i,y+j
          if 0<=X<1040 and 0<=Y<480 and sp[j,i,3]>0:
            a=sp[j,i,3]/255*w[4]*mm[Y,X];im[Y,X]=im[Y,X]*(1-a)+sp[j,i,:3]*a
  for ge in GE:                                          # glints as the spec says: rate per second, each a short life
    if len(gy):
      for _ in range(rng.poisson(ge['rate']*0.1)): k=int(rng.integers(len(gy)));GL.append([gx[k],gy[k],0.0,rng.uniform(*ge['life']),ge])
  for g_ in GL:
    g_[2]+=0.1;c,a=ramp(g_[4]['ramp'],min(.999,g_[2]/g_[3]));x,y=g_[0],g_[1]
    im[y,x]=im[y,x]*(1-a)+c*a
    if a>0.9 and g_[4].get('cross',0)>0 and 0<x<1039 and 0<y<479:
      for (dx,dy) in ((1,0),(-1,0),(0,1),(0,-1)): im[y+dy,x+dx]=im[y+dy,x+dx]*(1-a*0.5)+c*a*0.5
  GL[:]=[g_ for g_ in GL if g_[2]<g_[3]]
  for p in parts:
    u=p['t']/p['L'];c,a=ramp(p['r'],u);s=p['s'];s=int(round(s[0]+(s[1]-s[0])*u)) if isinstance(s,list) else s
    x,y=int(p['x']),int(p['y'])
    if p.get('st'):                                        # rain: a streak back along its fall
      L=p['st'];n=max(1e-6,math.hypot(p['vx'],p['vy']))
      for k in range(L):
        X,Y=int(p['x']-p['vx']/n*k),int(p['y']-p['vy']/n*k)
        if 0<=X<1040 and 0<=Y<480: im[Y,X]=im[Y,X]*(1-a)+c*a
    elif 0<=x<1040-s and 0<=y<480-s: im[y:y+s,x:x+s]=im[y:y+s,x:x+s]*(1-a)+c*a
  frames.append(Image.fromarray(im.astype(np.uint8)))
frames[0].save(sys.argv[3],save_all=True,append_images=frames[1:],duration=100,loop=0)
print(len(frames),[e['id'] for e in E])
