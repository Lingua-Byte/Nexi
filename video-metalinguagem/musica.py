# Trilha de 32 s, 120 BPM, sintetizada do zero (sem samples): python3 musica.py saida.wav
import numpy as np, wave, sys
SR=44100; BPM=120; B=60/BPM; T=32
n=int(SR*T); mix=np.zeros(n)
def add(sig,t0):
    i=int(t0*SR); j=min(n,i+len(sig)); mix[i:j]+=sig[:j-i]
def env(d,a=.005,r=.08):
    t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/a)*np.exp(-t/r); return t,e
def kick(): t,e=env(.35,.001,.12); f=50+90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*e*0.9
def snare(): t,e=env(.2,.001,.06); return (np.random.randn(len(t))*.5+np.sin(2*np.pi*190*t)*.4)*e*.5
def hat(): t,e=env(.05,.001,.015); return np.random.randn(len(t))*e*.18
def note(f,d,vol=.2,wav='sq',r=None):
    t,e=env(d,.005,r or d*.6); ph=2*np.pi*f*t
    w={'sq':np.sign(np.sin(ph))*.6+np.sin(ph)*.4,'tri':2/np.pi*np.arcsin(np.sin(ph)),'saw':((f*t)%1)*2-1}[wav]
    return w*e*vol
mid=lambda m:440*2**((m-69)/12)
# progressão alegre: C  G  Am  F (1 compasso cada = 4 tempos)
prog=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])]
melA=[72,72,74,76, 74,72,71,72, 69,71,72,74, 72,69,67,0]
melB=[76,77,79,76, 74,76,74,71, 72,74,76,72, 77,76,74,72]
np.random.seed(3)
for bar in range(16):
    root,ch=prog[bar%4]; t0=bar*4*B
    for k in range(4):
        add(kick(),t0+k*B) if k in(0,2) or bar>=12 else None
        if k in(1,3): add(snare(),t0+k*B)
        for h in range(2): add(hat(),t0+k*B+h*B/2)
        # baixo saltitante
        add(note(mid(root),B*.45,.28,'tri',.15),t0+k*B)
        add(note(mid(root+12),B*.3,.14,'tri',.08),t0+k*B+B/2)
    # acorde em síncope
    for off in(0.5,1.5,2.5,3.5):
        for m in ch: add(note(mid(m),B*.3,.045,'saw',.07),t0+off*B)
    # melodia (A nos compassos pares, B nos ímpares; pausa na intro)
    if bar>=1:
        mel=melA if (bar//2)%2==0 else melB
        part=mel[(bar%2)*8:(bar%2)*8+8]
        for i,m in enumerate(part):
            if m: add(note(mid(m),B*.45,.09,'sq',.12),t0+i*B/2)
# fade out
mix[-int(SR*.8):]*=np.linspace(1,0,int(SR*.8))
mix=np.tanh(mix*1.2); mix/=np.abs(mix).max()*1.1
st=np.int16(mix*32767)
with wave.open(sys.argv[1],'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes())
