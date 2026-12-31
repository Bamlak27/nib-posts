# SFX only, all real recordings from the Versilian Community Sample Library (CC0, github.com/sgossner/vcsl).
# Clips are only trimmed, levelled, faded and panned. No synthesis, no pitch-shifting, no music track.
import numpy as np,subprocess,glob,wave
R='/home/claude/sgossner/vcsl/Idiophones/Struck Idiophones/';SR=48000;T=10.0;N=int(SR*T);mix=np.zeros((N,2));C={}
def load(n):
    if n not in C:
        f=glob.glob(R+'**/'+glob.escape(n)+'.wav',recursive=True)[0]
        C[n]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f,'-af','highpass=f=140','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return C[n]
def put(n,t,db,a=0,d=None,fi=.003,fo=.25,pan=0,env=None):
    x=load(n);pk=np.abs(x).max();x=x[int(a*SR):int((a+d)*SR) if d else None].copy()/pk*10**(db/20)
    m=len(x);k=np.arange(m)/SR;x*=(np.minimum(1,k/fi)*np.minimum(1,(m/SR-k)/fo))[:,None]
    if env:x*=np.interp(k,*zip(*env))[:,None]
    x*=[min(1,1-pan),min(1,1+pan)];i=int(t*SR);m=min(m,N-i);mix[i:i+m]+=x[:m]
# room opens: a breath of wind chime; phone wakes: two soft glockenspiel notes
put('windchimes_slowDesc1',.05,-25,a=.7,d=1.5,fi=.3,fo=.9)
put('glock_medium_G5_01',.88,-15,d=1.6,fo=1);put('glock_medium_C6_01',.99,-14,d=1.6,fo=1)
# lights travel: sleigh-bell shake grows, chimes climb to the star, one note for each wrap
put('sleighbell1_shake1',1.48,-11,a=.02,d=3.15,fi=.12,fo=.3,env=[(0,.35),(1.5,.6),(2.9,1),(3.2,1)])
put('windchimes_slowAsc1',1.6,-13,a=1.76,d=4.6,fi=.6,fo=1.6)
for n,t,p in(('glock_medium_C5_01',1.61,.35),('glock_medium_G5_01',2.66,.3),('glock_medium_C6_01',3.49,.2),('glock_medium_G6_01',4.12,.05)):put(n,t,-13,d=2,fo=1.2,pan=p)
# star
put('glock_loud_C7_01',4.5,-9);put('glock_loud_C6_01',4.5,-9,d=3,fo=1.5)
for n in('sus_C5_r01_main','sus_E5_r01_main'):put(n,4.5,-16,d=3.6,fo=2)
put('Fing_Cymb',4.47,-20,d=1.8,fo=1.2);put('sleighbell2_hit_loud',4.42,-13);put('BellTree_Stroke_6_Mid',4.52,-17,d=2.2,fo=1.2)
# tagline words: light sleigh taps
for i,t in enumerate((5.0,5.16,5.32,5.48)):put('Sleighbells_Hit_rr%d_Mid'%(1+i%2),t,-20+i*.8,d=.7,fo=.4,pan=-.3+.2*i)
# glowing word writes on, then switches fully on
put('windchimes_asc1',5.62,-14,a=.22,d=3.2,fi=.05,fo=1.8);put('glock_loud_G5_01',6.8,-13,d=2.2,fo=1.3,pan=-.2)
# footer lands
put('Sleighbells_Hit_rr2_Mid',7.1,-13,d=1.8,fo=.8)
# bee hops along its line and lands
for n,t,p in(('glock_soft_C6_01',7.6,.1),('glock_soft_G6_01',7.95,.25),('glock_soft_C6_01',8.3,.4),('glock_medium_C7_01',8.55,.5)):put(n,t,-15,d=1.4,fo=.9,pan=p)
# last chord rings out
put('sus_C5_r01_main',8.75,-15,d=1.25,fo=.9);put('glock_medium_C6_01',8.75,-14,d=1.25,fo=.9);put('sleighbell2_hit_2',8.63,-17,d=1.2,fo=.7)
mix[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]
print('raw peak dB',20*np.log10(np.abs(mix).max()));assert np.abs(mix).max()<1.6
mix/=max(1,np.abs(mix).max()/.95)
w=wave.open('anim45/sfx_raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
