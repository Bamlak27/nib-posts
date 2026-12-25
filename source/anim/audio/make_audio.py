import numpy as np, json, wave
SR=48000; T=10.0; N=int(SR*T)
rng=np.random.default_rng(7)
mus=np.zeros((N,2)); sfx=np.zeros((N,2))
def note_f(n): return 440*2**((n-69)/12)
def add(buf,t0,sig,pan=0.0,g=1.0):
    i=int(t0*SR); 
    if i>=N: return
    s=sig[:N-i]*g; l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
    buf[i:i+len(s),0]+=s*l*1.41; buf[i:i+len(s),1]+=s*r*1.41
def bell(f,dur):  # glockenspiel/celesta-like additive tone
    t=np.arange(int(SR*dur))/SR
    parts=[(1,1,2.2),(2.0,.35,3.5),(3.0,.18,5),(4.2,.12,7),(5.4,.06,9)]
    s=sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,a,d in parts)
    att=np.minimum(1,t/0.004); return s*att*0.5
def pluck(f,dur):
    t=np.arange(int(SR*dur))/SR
    s=(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))*np.exp(-t*4.5)
    return s*np.minimum(1,t/0.006)*0.55
def pad(fs,dur):
    t=np.arange(int(SR*dur))/SR
    s=sum(np.sin(2*np.pi*f*t)+0.25*np.sin(2*np.pi*2.003*f*t) for f in fs)/len(fs)
    env=np.minimum(1,t/0.15)*np.minimum(1,(dur-t)/0.25)
    return s*env*0.22
def jingle(dur=0.25,bright=1.0):  # sleigh bell shake
    n=int(SR*dur); t=np.arange(n)/SR; s=np.zeros(n)
    for _ in range(14):
        f=rng.uniform(4500,9000); ph=rng.uniform(0,6.28); d=rng.uniform(18,40); o=rng.uniform(0,0.05)
        tt=np.clip(t-o,0,None); s+=np.sin(2*np.pi*f*tt+ph)*np.exp(-tt*d)*(t>=o)
    s+=rng.normal(0,1,n)*np.exp(-t*30)*0.3
    return s/14*bright
bpm=200; b=60/bpm; t0=0.2
E,F,G,C5,D,G4,C4=64,65,67,72,62,55,60
# melody: (pitch, beats) bars 1-4 then 13-16 of Jingle Bells chorus (public domain)
mel=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(60,1.5),(D,.5),(E,4),
     (F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G,1),(G,1),(F,1),(D,1),(60,4)]
mel=[(p+12,d) for p,d in mel]   # one octave up, bell register
t=t0
for p,d in mel:
    add(mus,t,bell(note_f(p),max(1.2,d*b+0.8)),pan=0.1,g=0.7); t+=d*b
chords=[[60,64,67],[60,64,67],[60,64,67],[60,64,67],[65,69,72],[60,64,67],[55,59,65],[60,64,67]]
bass=[48,48,48,48,41,48,43,48]
for i,(ch,bs) in enumerate(zip(chords,bass)):
    tb=t0+i*4*b
    add(mus,tb,pad([note_f(x) for x in ch],4*b+0.1),g=0.55)
    for k in (0,2): add(mus,tb+k*b,pluck(note_f(bs if k==0 else bs+7),1.0),pan=-0.2,g=0.55)
# sleigh bells: every beat, plus offbeat shakes
nb=int(32)
for k in range(nb+2):
    add(mus,t0+k*b,jingle(0.25,1.0),pan=0.35,g=0.33)
    add(mus,t0+k*b+b/2,jingle(0.15,0.6),pan=0.35,g=0.2)
# final ring-out shimmer under last chord
# ---- SFX ----
def whoosh(dur,up=True):
    n=int(SR*dur); x=rng.normal(0,1,n); t=np.arange(n)/SR
    # moving lowpass via cumulative one-pole with varying coefficient
    fc=np.linspace(400,5000,n) if up else np.linspace(5000,400,n)
    a=np.exp(-2*np.pi*fc/SR); y=np.zeros(n); acc=0.0
    for i in range(n): acc=a[i]*acc+(1-a[i])*x[i]; y[i]=acc
    env=np.sin(np.pi*np.clip(t/dur,0,1))**2
    return y*env*2.2
def ping(f,dur=0.6): return bell(f,dur)*0.9
def shimmer(dur=1.2,f0=2000,f1=6000,count=22):
    n=int(SR*dur); s=np.zeros(n)
    for k in range(count):
        tt=k/count*dur*0.7; f=f0*(f1/f0)**(k/count)
        g=bell(f,0.5); i=int(tt*SR); s[i:i+len(g)]+=g[:n-i]*(0.5+0.5*k/count)
    return s/4
def pop(dur=0.12):
    t=np.arange(int(SR*dur))/SR; f=600*np.exp(-t*25)+250
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
add(sfx,0.35,shimmer(1.4),pan=0,g=0.55)                 # star glow
meta=json.load(open('../meta.json'))
# phone light-up order mirrors the animation timing
rows={}
for p in meta['phones']: rows.setdefault(p['row'],[]).append(p)
rk=sorted(rows)
pent=[84,86,88,91,93,96,98,100]
for ri,r in enumerate(rk):
    for ci,p in enumerate(rows[r]):
        tt=1.0+ri*0.42+ci*0.09
        add(sfx,tt,ping(note_f(pent[min(ri+ci,7)]+0),0.5),pan=(p['x']/meta['ext']-0.5)*1.2,g=0.16)
add(sfx,3.18,whoosh(0.55),g=0.22)    # Merry
add(sfx,3.45,whoosh(0.5),g=0.18)     # Christmas!
add(sfx,4.08,pop(),g=0.35)           # pill pop
add(sfx,4.1,ping(note_f(96),0.7),g=0.12)
add(sfx,4.25,whoosh(0.6,up=False),g=0.16)  # footer slide
add(sfx,4.8,shimmer(0.9,3000,7000,14),g=0.35)  # CTA sparkle
add(sfx,8.4,shimmer(1.5,1800,6500,20),g=0.4)   # end sparkle
mix=mus*0.85+sfx
tt=np.arange(N)/SR
mix*=np.minimum(1,tt/0.05)[:,None]*np.clip((T-tt)/0.6,0,1)[:,None]
pk=np.abs(mix).max(); mix=mix/pk*0.89
# gentle soft clip
mix=np.tanh(mix*1.1)/np.tanh(1.1)*0.95
pcm=(mix*32767).astype(np.int16)
with wave.open('xmas_audio.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
print('ok',pk)
