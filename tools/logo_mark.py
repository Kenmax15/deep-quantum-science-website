import math
G='#d4af37'; R='#e0283c'; T='#f5f0e5'; GAP=15
def branch(sign,g,x0=40,cx=50,cy=50,k=1.0,n=80):
    pts=[(cx+(-x0+2*x0*i/n), cy-sign*math.sqrt((k*(-x0+2*x0*i/n))**2+g*g)) for i in range(n+1)]
    return 'M'+' L'.join(f'{a:.2f},{b:.2f}' for a,b in pts)
def mark(v,size,g=GAP):
    x0=40 if v!=3 else 31; sw=7 if v!=3 else 6
    s=f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" fill="none" stroke-linecap="round">'
    if v==2: s+=f'<path d="M14,86 L86,14 M14,14 L86,86" stroke="{T}" stroke-width="1.6" stroke-dasharray="3 4" opacity=".5"/>'
    if v==3: s+=f'<circle cx="50" cy="50" r="46" stroke="{G}" stroke-width="3"/>'
    s+=f'<path d="{branch(1,g,x0,k=.95)}" stroke="{G}" stroke-width="{sw}"/><path d="{branch(-1,g,x0,k=.95)}" stroke="{G}" stroke-width="{sw}"/>'
    if v==1: s+=f'<circle cx="50" cy="50" r="4.5" fill="{R}" stroke="none"/>'
    else:
        x=-17; y=math.sqrt((.95*x)**2+g*g); s+=f'<circle cx="{50+x:.1f}" cy="{50+y:.1f}" r="6" fill="{R}" stroke="none"/>'
    return s+'</svg>'
names={1:('A · Le croisement nu','Deux niveaux qui se repoussent sans jamais se toucher ; le point rouge marque l’écart (le gap).'),
       2:('B · Avec les niveaux diabatiques','Le X en pointillés est le croisement qui aurait lieu sans couplage ; le point rouge est l’état qui suit son niveau.'),
       3:('C · Dans un cercle','Une version-sceau, compacte, pour le favicon et les avatars.')}
cards=''
for v,(t,d) in names.items():
    cards+=f'''<div class="card"><div class="lock">{mark(v,108)}<div class="wm">Deep Quantum Science</div></div>
<div class="row"><span class="fav">{mark(v,32)}<i>32 px</i></span><span class="fav">{mark(v,16)}<i>16 px</i></span><span class="light">{mark(v,56).replace(G,'#8a6810').replace(T,'#121212')}<b>Deep Quantum Science</b></span></div><h3>{t}</h3><p>{d}</p></div>'''
open('logos.html','w').write(f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:P;src:url(plex-sans.woff2);font-weight:100 700}}
body{{margin:0;background:#0b0b0c;color:{T};font-family:P,sans-serif;width:1500px}}.grid{{display:grid;grid-template-columns:repeat(3,1fr)}}
.card{{padding:44px 40px;border-right:1px solid #2f2c31}}.lock{{display:flex;align-items:center;gap:18px}}.wm{{font-size:30px;font-weight:500;letter-spacing:-.01em;line-height:1.1;max-width:9ch}}
.row{{display:flex;align-items:center;gap:22px;margin-top:28px}}.fav{{display:flex;align-items:center;gap:6px;color:#a9a398;font-size:12px}}
.light{{display:flex;align-items:center;gap:10px;background:#f6f4ef;color:#121212;padding:10px 14px;border-radius:6px}}.light b{{font-weight:500;font-size:17px}}
h3{{color:{G};font-weight:600;font-size:19px;margin:26px 0 6px}}p{{margin:0;color:#d9d3c5;font-size:15px;line-height:1.5}}</style><div class=grid>{cards}</div>''')
for v,n in ((1,'a'),(2,'b'),(3,'c')): open(f'mark_{n}.svg','w').write(mark(v,100).replace(' width="100" height="100"',' xmlns="http://www.w3.org/2000/svg"'))
