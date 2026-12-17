import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
THEME=os.environ.get('FIG_THEME','gold')
if THEME=='lime-light':   # light theme of the version "Agence": white paper, dark olive ink
    BG='#ffffff'; GOLD='#4a6600'; RED='#a9c25a'; IVORY='#152000'
elif THEME=='lime':   # black and lime (version "Agence")
    BG='#000000'; GOLD='#cdff3d'; RED='#5f7d0a'; IVORY='#ffffff'
else:               # black, red and gold
    BG='#0b0b0c'; GOLD='#d4af37'; RED='#e0283c'; IVORY='#f5f0e5'
CM=LinearSegmentedColormap.from_list('dqs',[(0,BG),(.35,{'lime':'#1f2a04','lime-light':'#e4efbd'}.get(THEME,'#5a0d14')),(.62,RED),(.82,GOLD),(1,IVORY)])
# Computes the figures of the home page. Full-size PNG/WebP go to .figures/; the site uses 720 px WebP copies in site/assets/figures/.
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','.figures',THEME); os.makedirs(OUT,exist_ok=True)
def save(fig,name,q=82):
    fig.savefig(f'{OUT}/{name}.png',dpi=100,facecolor=BG); plt.close(fig)
    Image.open(f'{OUT}/{name}.png').convert('RGB').save(f'{OUT}/{name}.webp',quality=q,method=6)
def canvas():
    fig=plt.figure(figsize=(10,10)); ax=fig.add_axes([0,0,1,1]); ax.set_facecolor(BG); ax.axis('off'); return fig,ax

# 1 Landau-Zener-Stueckelberg interference: long-time averaged upper-level population
def lzs():
    w=1.0; D=0.45*w; N=700
    e0=np.linspace(-9,9,460); A=np.linspace(0,16,460)
    E,AA=np.meshgrid(e0,A); dt=2*np.pi/w/N
    U=np.zeros(E.shape+(2,2),complex); U[...,0,0]=U[...,1,1]=1
    for k in range(N):
        t=(k+.5)*dt; hz=-(E+AA*np.cos(w*t))/2; hx=-D/2*np.ones_like(E)
        n=np.sqrt(hx**2+hz**2); c=np.cos(n*dt); s=np.sin(n*dt)/n
        S=np.empty_like(U); S[...,0,0]=c-1j*s*hz; S[...,1,1]=c+1j*s*hz; S[...,0,1]=S[...,1,0]=-1j*s*hx
        U=np.einsum('...ij,...jk->...ik',S,U)
    ev,V=np.linalg.eig(U)
    V=V/np.linalg.norm(V,axis=-2,keepdims=True)
    P=np.sum(np.abs(V[...,0,:])**2*np.abs(V[...,1,:])**2,axis=-1)  # |<up|u>|^2 |<u|down>|^2
    fig,ax=canvas(); ax.imshow(P,origin='lower',cmap=CM,aspect='auto',interpolation='bilinear',vmin=0,vmax=.5); save(fig,'lzs-interference')
# 2 Rabi chevron
def rabi():
    d=np.linspace(-4,4,800); t=np.linspace(0,14,800); Dd,T=np.meshgrid(d,t); O=1
    W=np.sqrt(O**2+Dd**2); P=O**2/W**2*np.sin(W*T/2)**2
    fig,ax=canvas(); ax.imshow(P,origin='lower',cmap=CM,aspect='auto',interpolation='bilinear'); save(fig,'rabi-chevron')
# 3 Standard map (periodically kicked rotor), stroboscopic phase portrait
def stdmap():
    K=0.971635; rng=np.random.default_rng(3); fig,ax=canvas()
    th0=rng.uniform(0,2*np.pi,260); p0=rng.uniform(0,2*np.pi,260)
    th,p=th0.copy(),p0.copy(); X=[];Y=[]
    for n in range(600):
        p=(p+K*np.sin(th))%(2*np.pi); th=(th+p)%(2*np.pi); X.append(th.copy()); Y.append(p.copy())
    X=np.concatenate(X); Y=np.concatenate(Y); col=np.repeat(np.linspace(0,1,260)[None,:],600,0).ravel()
    ax.scatter(X,Y,s=.6,c=col,cmap=LinearSegmentedColormap.from_list('g',[RED,GOLD,IVORY]),linewidths=0,alpha=.9)
    ax.set_xlim(0,2*np.pi); ax.set_ylim(0,2*np.pi); save(fig,'kicked-rotor-phase-portrait',q=70)
# 4 Floquet quasienergies of a driven spin-1 (three-level) system vs driving amplitude
def floquet():
    Sx=np.array([[0,1,0],[1,0,1],[0,1,0]])/np.sqrt(2); Sz=np.diag([1,0,-1]).astype(float)
    w=1.0; D=0.55; e0=0.62; A=np.linspace(0,12,1400); N=420; dt=2*np.pi/w/N
    U=np.broadcast_to(np.eye(3,dtype=complex),(len(A),3,3)).copy()
    for k in range(N):
        t=(k+.5)*dt; H=D*Sx[None]+0.31*(Sz@Sz)[None]+((e0+A*np.cos(w*t))[:,None,None])*Sz[None]
        ev,V=np.linalg.eigh(H); S=np.einsum('aij,aj,akj->aik',V,np.exp(-1j*ev*dt),V.conj()); U=np.einsum('aij,ajk->aik',S,U)
    q=-np.angle(np.linalg.eigvals(U))/(2*np.pi)  # quasienergy / omega in (-1/2,1/2]
    fig,ax=canvas()
    for sh in (-1,0,1):
        ax.scatter(np.repeat(A,3),(q.ravel()+sh),s=2.2,c=GOLD,linewidths=0)
    ax.set_xlim(0,12); ax.set_ylim(-.5,.5); save(fig,'floquet-quasienergies')
# 5 Level statistics of a disordered Heisenberg chain: ergodic (Wigner-Dyson) vs localized (Poisson)
def levels():
    from itertools import combinations
    L=12; states=[sum(1<<i for i in c) for c in combinations(range(L),L//2)]; idx={s:i for i,s in enumerate(states)}; n=len(states)
    rng=np.random.default_rng(1)
    def rvals(W,R=24):
        out=[]
        for r in range(R):
            h=rng.uniform(-W,W,L); H=np.zeros((n,n))
            for a,s in enumerate(states):
                for i in range(L-1):
                    b1=(s>>i)&1; b2=(s>>(i+1))&1
                    H[a,a]+=.25 if b1==b2 else -.25
                    if b1!=b2: H[idx[s^(3<<i)],a]+=.5
                H[a,a]+=sum(h[i]*(((s>>i)&1)-.5) for i in range(L))
            e=np.linalg.eigvalsh(H); e=e[n//4:3*n//4]; s=np.diff(e); r=np.minimum(s[1:],s[:-1])/np.maximum(s[1:],s[:-1]); out.append(r)
        return np.concatenate(out)
    rE=rvals(0.6); rL=rvals(8.0)
    fig,ax=canvas(); bins=np.linspace(0,1,34)
    for r,c in ((rL,RED),(rE,GOLD)):
        ax.hist(r,bins=bins,density=True,color=c,alpha=.22,histtype='stepfilled')
        ax.hist(r,bins=bins,density=True,color=c,lw=3,histtype='step')
    x=np.linspace(0,1,300)
    ax.plot(x,2/(1+x)**2,color=IVORY,lw=2.2,ls=(0,(4,3)))                       # Poisson
    ax.plot(x,(27/4)*(x+x**2)/(1+x+x**2)**2.5,color=IVORY,lw=2.2)               # GOE surmise (Atas et al.)
    ax.set_xlim(0,1); ax.set_ylim(0,2.3); save(fig,'level-statistics-mbl')
    return float(rE.mean()), float(rL.mean())
# 6 Multilevel Landau-Zener: a fan of avoided crossings
def crossings():
    rng=np.random.default_rng(7); n=7; t=np.linspace(-6,6,900)
    beta=np.linspace(-1.2,1.2,n); off=rng.uniform(-1.5,1.5,n); V=rng.normal(0,.18,(n,n)); V=(V+V.T)/2; np.fill_diagonal(V,0)
    E=np.array([np.linalg.eigvalsh(np.diag(beta*tt+off)+V) for tt in t])
    fig,ax=canvas()
    for k in range(n): ax.plot(t,beta[k]*t+off[k],color=RED,lw=1,alpha=.45,ls=(0,(3,4)))
    for k in range(n): ax.plot(t,E[:,k],color=GOLD,lw=2.6)
    ax.set_xlim(-6,6); ax.set_ylim(-6,6); save(fig,'multilevel-landau-zener')
import time
for f in (rabi,stdmap,crossings,lzs,floquet):
    t0=time.time(); f(); print(f.__name__, round(time.time()-t0,1),'s')
t0=time.time(); print('levels <r>', levels(), round(time.time()-t0,1),'s')
