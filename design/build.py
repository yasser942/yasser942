"""Draws the profile page's images: the hero banner, the tool tiles and the contact buttons.

Text is drawn as outlines, because GitHub shows SVGs without loading fonts. To change
the wording, edit it here and run, from the repository root:

    pip install uharfbuzz
    python design/build.py

Lettering: Kufam (SIL OFL). Logos: Simple Icons (CC0). Both are downloaded on first run.
"""
import math,os,random,re,urllib.request
import uharfbuzz as hb

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE=os.path.join(ROOT,'design','.cache')
def fetch(name,url):
    path=os.path.join(CACHE,name)
    if not os.path.exists(path): os.makedirs(CACHE,exist_ok=True); urllib.request.urlretrieve(url,path)
    return path
K=fetch('kufam.ttf','https://raw.githubusercontent.com/google/fonts/main/ofl/kufam/Kufam%5Bwght%5D.ttf')

_c={}
def _font(path,var):
    k=(path,tuple(sorted(var.items())))
    if k not in _c:
        face=hb.Face(hb.Blob.from_file_path(path)); f=hb.Font(face)
        if var: f.set_variations(var)
        _c[k]=(f,face.upem)
    return _c[k]
def text(path,s,size,var={},rtl=False,track=0,feat=None):
    """Return (path d, width) with the baseline at y=0, x starting at 0."""
    f,upem=_font(path,var); b=hb.Buffer(); b.add_str(s); b.guess_segment_properties()
    if rtl: b.direction='rtl'
    hb.shape(f,b,feat or {}); k=size/upem; x=0; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        ox,oy=x+p.x_offset*k,-p.y_offset*k
        def X(v): return f'{ox+v*k:.1f}'.rstrip('0').rstrip('.')
        def Y(v): return f'{oy-v*k:.1f}'.rstrip('0').rstrip('.')
        df=hb.DrawFuncs()
        df.set_move_to_func(lambda a,c,_:out.append(f'M{X(a)} {Y(c)}'))
        df.set_line_to_func(lambda a,c,_:out.append(f'L{X(a)} {Y(c)}'))
        df.set_quadratic_to_func(lambda a,c,d,e,_:out.append(f'Q{X(a)} {Y(c)} {X(d)} {Y(e)}'))
        df.set_cubic_to_func(lambda a,c,d,e,g,h,_:out.append(f'C{X(a)} {Y(c)} {X(d)} {Y(e)} {X(g)} {Y(h)}'))
        df.set_close_path_func(lambda _:out.append('Z'))
        f.draw_glyph(i.codepoint,df)
        x+=p.x_advance*k+track
    return ''.join(out),x-track

P=lambda r,d:(r*math.cos(math.radians(d)),r*math.sin(math.radians(d)))
n=lambda v:(f'{v:.2f}'.rstrip('0').rstrip('.') or '0').replace('-0','0') if abs(v)<.005 else f'{v:.2f}'.rstrip('0').rstrip('.')
poly=lambda pts:'M'+'L'.join(f'{n(x)} {n(y)}' for x,y in pts)+'Z'

def geometry(a,theta):
    """Hankin's method on the 4.8.8 tiling: rays leave every edge midpoint at angle theta."""
    R=a/2; half=math.radians(90-theta)
    def inner(R,step):           # where rays of neighbouring midpoints meet
        s=math.radians(step/2); t=math.tan(half)
        return R*t/(math.sin(s)+math.cos(s)*t)
    r8=inner(R,45); m=a*(math.sqrt(2)-1)/2; r4=inner(m,90)
    s8=[P(R if i%2==0 else r8,i*22.5) for i in range(16)]
    s4=[P(m if i%2==0 else r4,45+i*45) for i in range(8)]
    c=(a/2,a/2)
    # dart around the tiling vertex between octagon(0,0), octagon(1,0) and the square at (a/2,a/2)
    A=P(r8,22.5); B=(a-A[0],A[1]); T0=(a/2,0); T1=P(R,45); T2=(a-T1[0],T1[1])
    S=(a/2,a/2-r4)
    dart=[T0,A,T1,S,T2,B]
    return dict(R=R,r8=r8,m=m,r4=r4,s8=s8,s4=s4,dart=dart)

THEMES={
 'light':dict(bg='#F3F8FA',edge='#D5E3EA',name='#14245C',ar='#0F8C93',role='#3F4F78',line='#1F3F9E',lo=.20,
              star='#1F3F9E',ring='#1AA3A8',core='#F3F8FA',dart='#BFE4E4',small='#E4553C',grout='#F3F8FA'),
 'dark':dict(bg='#0E1836',edge='#22325F',name='#F2F7FA',ar='#4CC9CB',role='#B4C3E4',line='#7FA0F2',lo=.26,
              star='#3459CC',ring='#4CC9CB',core='#0E1836',dart='#17566F',small='#F0674E',grout='#0E1836'),
}
W,H=1200,440
def hero(t):
    c=THEMES[t]; a=124; g=geometry(a,61); random.seed(11)
    x0,y0=W-a*.5+4,H/2                       # a star is centred vertically
    defs=[f'<path id="s" d="{poly(g["s8"])}"/>',f'<path id="q" d="{poly(g["s4"])}"/>']
    ri=g['r8']*.80; ro=[P(ri if i%2==0 else ri*.765,i*22.5) for i in range(16)]
    defs.append(f'<g id="r"><path d="{poly(ro)}" fill="{c["ring"]}"/><path d="{poly([(x*.52,y*.52) for x,y in ro])}" fill="{c["core"]}" transform="rotate(22.5)"/></g>')
    for k in range(4):
        rot=[(x*math.cos(k*math.pi/2)-y*math.sin(k*math.pi/2),x*math.sin(k*math.pi/2)+y*math.cos(k*math.pi/2)) for x,y in g['dart']]
        defs.append(f'<path id="d{k}" d="{poly(rot)}"/>')
    octo=[P(a/2/math.cos(math.radians(22.5)),22.5+i*45) for i in range(8)]
    rays=''.join(f'M{n(P(a/2,d)[0])} {n(P(a/2,d)[1])}L{n(-P(a/2,d)[0])} {n(-P(a/2,d)[1])}' for d in (0,45,90,135))
    defs.append(f'<g id="k"><circle r="{n(a/2)}" pathLength="1"/><circle r="{n(g["r8"])}" pathLength="1"/><path d="{poly(octo)}" pathLength="1"/><path d="{rays}" pathLength="1"/></g>')
    full_x=W-a*3.1                            # glazed from here to the right
    cons,out,fill,rings=[],[],[],[]
    delay=lambda x:max(0,(x-560)/640)
    prog=lambda x,y:(x-full_x)/a+random.uniform(-.55,.55)
    for i in range(-7,2):
        for j in range(-3,4):
            x,y=x0+i*a,y0+j*a
            if -a<y<H+a and x<W+a:
                p=prog(x,y); d=delay(x); at=f'transform="translate({n(x)} {n(y)})"'
                f=max(0,min(1,(x-430)/330))
                if f>0 and p<.9: cons.append(f'<g {at} opacity="{f:.2f}"><use href="#k" class="k" style="--d:{d*.8:.2f}s"/></g>')
                if -1.15<p<=0 and 0<y<H and x>700: out.append(f'<g {at}><use href="#s" class="o" style="--d:{.7+d:.2f}s"/></g>')
                if p>0:
                    fill.append(f'<g {at}><use href="#s" class="t" fill="{c["star"]}" style="--d:{.9+d:.2f}s"/></g>')
                    rings.append(f'<g {at}><g class="t" style="--d:{1.15+d:.2f}s"><use href="#r" class="w" style="--w:{3+d*1.6+(j+3)*.12:.2f}s"/></g></g>')
            sx,sy=x+a/2,y+a/2
            if -a<sy<H+a and prog(sx,sy)>.05:
                fill.append(f'<g transform="translate({n(sx)} {n(sy)})"><use href="#q" class="t" fill="{c["small"]}" style="--d:{1.05+delay(sx):.2f}s"/></g>')
            for k in range(4):
                v=P(1,45+0); dx,dy=[(a/2,a*.29),(-a*.29,a/2),(-a/2,-a*.29),(a*.29,-a/2)][k]
                # each dart belongs to one edge; draw k=0..3 of every octagon once
                if -a<y+dy<H+a and prog(x+dx,y+dy)>.25:
                    fill.append(f'<g transform="translate({n(x)} {n(y)})"><use href="#d{k}" class="t" fill="{c["dart"]}" style="--d:{.95+delay(x+dx):.2f}s"/></g>')
    nm,w1=text(K,'Yasser El Hasan',80,{'wght':700}); ar,w2=text(K,'ياسر الحسن',86,{'wght':700},True); ro_,_=text(K,'Backend, mobile and Mac developer',33,{'wght':500})
    css='''.k{fill:none;stroke-width:1.3}.k,.k *{stroke-dasharray:1;animation:draw 1.5s var(--d) cubic-bezier(.4,0,.2,1) backwards}
.o{fill:none;stroke-width:2;stroke-linejoin:round;animation:in .7s var(--d) ease-out backwards}
.t{transform-box:fill-box;transform-origin:center;animation:set .9s var(--d) cubic-bezier(.2,.9,.3,1) backwards}
.w{animation:turn 9s var(--w) cubic-bezier(.6,0,.2,1) infinite}
@keyframes draw{from{stroke-dashoffset:1}}
@keyframes in{from{opacity:.25}}
@keyframes set{from{transform:scale(.34)}}
@keyframes turn{0%{transform:rotate(0)}16%,to{transform:rotate(45deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Yasser El Hasan, ياسر الحسن. Backend, mobile and Mac developer">
<style>{css}</style>
<defs>{"".join(defs)}<clipPath id="p"><rect width="{W}" height="{H}" rx="26"/></clipPath></defs>
<g clip-path="url(#p)"><rect width="{W}" height="{H}" fill="{c["bg"]}"/>
<g stroke="{c["line"]}" stroke-opacity="{c["lo"]}">{"".join(cons)}</g>
<g stroke="{c["line"]}">{"".join(out)}</g>
<g stroke="{c["grout"]}" stroke-width="4.5" stroke-linejoin="round">{"".join(fill)}</g>
{"".join(rings)}</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="25" fill="none" stroke="{c["edge"]}" stroke-width="2"/>
<g transform="translate(60 156)"><path fill="{c["name"]}" d="{nm}"/></g>
<g transform="translate(60 262)"><path fill="{c["ar"]}" d="{ar}"/></g>
<g transform="translate(61 346)"><path fill="{c["role"]}" d="{ro_}"/></g>
</svg>'''

def logo(name):
    p=fetch(f"{name}.svg",f"https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{name}.svg")
    return re.search(r'<path d="([^"]+)"',open(p).read()).group(1)
TOOLS=[('php','PHP'),('laravel','Laravel'),('filament','Filament'),('mysql','MySQL'),('react','React'),('tailwindcss','Tailwind CSS'),
       ('typescript','TypeScript'),('react','React Native'),('expo','Expo'),('flutter','Flutter'),('kotlin','Kotlin'),('swift','Swift')]
def tile(i,icon,label):
    alt=(i//6+i)%2; bg,cn=(('#1F3F9E','#1AA3A8'),('#0E747B','#1F3F9E'))[alt]
    S=144; m=2; w=S-2*m; full=[P(1 if j%2==0 else .765,j*22.5) for j in range(16)]; star=poly([(x*29,y*29) for x,y in full]); core=poly([(x*13,y*13) for x,y in full])
    corners=''.join(f'<g transform="translate({x} {y})"><path d="{star}" fill="#BFE4E4"/><path d="{core}" fill="#E4553C"/></g>' for x in (m,S-m) for y in (m,S-m))
    size=16.5; d,wd=text(K,label,size,{'wght':600})
    if wd>104: size*=104/wd; d,wd=text(K,label,size,{'wght':600})
    k=3 if icon=='filament' else 2.15
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" role="img" aria-label="{label}"><defs><clipPath id="c"><rect x="{m}" y="{m}" width="{w}" height="{w}" rx="3"/></clipPath></defs><g clip-path="url(#c)"><rect width="{S}" height="{S}" fill="{bg}"/>{corners}</g><path fill="#fff" transform="translate({n(72-12*k)} {n(61-12*k)}) scale({k})" d="{logo(icon)}"/><path fill="#fff" transform="translate({n(72-wd/2)} 111)" d="{d}"/></svg>'''
LI='M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452z'
MAIL='M2 5.5h20v13H2zM2.5 6l9.5 7.5L21.5 6'
def button(label,bg,icon,stroke=False):
    d,wd=text(K,label,19,{'wght':600}); w=round(wd+82); g=geometry(26,61)
    ic=f'<path d="{icon}" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>' if stroke else f'<path d="{icon}" fill="#fff"/>'
    return w,f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 50" width="{w}" height="50" role="img" aria-label="{label}"><rect width="{w}" height="50" rx="10" fill="{bg}"/><g transform="translate(22 14) scale(.92)">{ic}</g><path fill="#fff" transform="translate(56 31.5)" d="{d}"/></svg>'
if __name__=='__main__':
    for i,(ic,l) in enumerate(TOOLS): open(f"{ROOT}/assets/tools/{l.lower().replace(' ','-')}.svg",'w').write(tile(i,ic,l))
    for f,l,bg,ic,st in (('email','Email me','#1F3F9E',MAIL,True),('linkedin','LinkedIn','#0E747B',LI,False)):
        w,s=button(l,bg,ic,st); open(f'{ROOT}/assets/{f}.svg','w').write(s); print(f,w)
    for t in THEMES:
        s=hero(t); open(f'{ROOT}/assets/hero-{t}.svg','w').write(s); print(t,len(s))
