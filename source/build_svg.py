# Draws the header cat and the "Days online" chart, in light, dark and phone versions.
# The cat walks if a project was opened or updated in the last 14 days. If not, it sleeps.
# Usage: python3 source/build_svg.py media   (needs pillow, fonttools, brotli)
import base64,io,json,os,sys,urllib.request,datetime as dt
from zoneinfo import ZoneInfo
from pathlib import Path
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
HERE=SITE=Path(__file__).parent;OUT=Path(sys.argv[1]);NY=ZoneInfo('America/New_York')
D=json.load(open(HERE/'works.json'));TODAY=dt.datetime.now(NY).date()
def pushed():
    # Last push to each public repo, except this one. On any failure, works.json alone decides.
    try:
        q=urllib.request.Request('https://api.github.com/users/theclancyjack/repos?per_page=100&sort=pushed',headers={'User-Agent':'profile-readme'})
        if os.environ.get('GITHUB_TOKEN'):q.add_header('Authorization','Bearer '+os.environ['GITHUB_TOKEN'])
        return [dt.datetime.fromisoformat(x['pushed_at'].replace('Z','+00:00')).astimezone(NY).date() for x in json.load(urllib.request.urlopen(q,timeout=20)) if x['name']!='theclancyjack' and not x['fork']]
    except Exception as e:print('no repo dates:',e);return []
b64=lambda b:base64.b64encode(b).decode()
def font(f,text):
    o=subset.Options();o.flavor='woff2';t=TTFont(SITE/f,recalcTimestamp=False);s=subset.Subsetter(o);s.populate(text=text);s.subset(t);b=io.BytesIO();t.flavor='woff2';t.save(b);return b64(b.getvalue())
S=Image.open(SITE/'cats.webp').convert('RGBA');C=320
cell=lambda c,r:S.crop((c*C,r*C,c*C+C,r*C+C))
def strip(fr):
    im=Image.new('RGBA',(200*len(fr),200))
    for i,f in enumerate(fr):im.paste(f.resize((200,200),Image.LANCZOS),(i*200,0))
    b=io.BytesIO();im.save(b,'WEBP',quality=82,method=6);return b64(b.getvalue())
walk=strip([cell(i,0) for i in range(10)]+[cell(i,1) for i in range(2)])
def sit(b,h):x=cell(*b);x.alpha_composite(cell(*h));return x
sits=strip([sit((3,2),(7,4)),sit((4,2),(7,4)),sit((5,2),(7,2)),sit((6,2),(7,4))])
sleep=strip([cell(i,4) for i in range(1,5)])
TH={'light':('#1f2328','#59636e','#d1d9e0','#1f4fb0'),'dark':('#f0f6fc','#9198a1','#3d444d','#7aa7ff')}
last=max([dt.date.fromisoformat(d) for w in D['works'] for d in [w['open'],*w['days']]]+pushed());AWAKE=(TODAY-last).days<=14
def head(th,W,name):
    ink,mut,line,_=TH[th];H=150 if W>500 else 170;K=112;base=H-10;fs=46 if W>500 else 42;ty=60 if W>500 else 46
    mid=W*.62 if W>500 else W*.5
    y=base-K*.985
    img=lambda d,n,c,s:f'<svg width="{K}" height="{K}" viewBox="0 0 200 200"><image class="{c}" width="{200*n}" height="200" href="data:image/webp;base64,{d}"/></svg>'
    if AWAKE:
        cat=f'<g class="go"><g class="w">{img(walk,12,"wf",1)}</g><g class="s">{img(sits,4,"sf",1)}</g></g>'
        css=f'''.go{{transform:translate({mid}px,{y}px);animation:go 26s linear infinite}}.w{{opacity:0;animation:w 26s step-end infinite}}.s{{animation:s 26s step-end infinite}}
.wf{{animation:wf 1.05s steps(12) infinite}}.sf{{animation:sf 2.4s steps(4) infinite}}
@keyframes go{{0%{{transform:translate({W}px,{y}px)}}38%,58%{{transform:translate({mid}px,{y}px)}}100%{{transform:translate({-K}px,{y}px)}}}}
@keyframes w{{0%{{opacity:1}}38%{{opacity:0}}58%,100%{{opacity:1}}}}@keyframes s{{0%{{opacity:0}}38%{{opacity:1}}58%,100%{{opacity:0}}}}
@keyframes wf{{to{{transform:translateX(-2400px)}}}}@keyframes sf{{to{{transform:translateX(-800px)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}'''
    else:
        cat=f'<g transform="translate({mid} {y})">{img(sleep,4,"sf",1)}</g>';css='.sf{animation:sf 3.6s steps(4) infinite}@keyframes sf{to{transform:translateX(-800px)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    (OUT/name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="theclancyjack. Tech and music bastard. An engraved cat walks along a line."><style>@font-face{{font-family:F;src:url(data:font/woff2;base64,{font('fell.woff2','theclancyjack')})}}@font-face{{font-family:I;src:url(data:font/woff2;base64,{font('fell-i.woff2','Tech and music bastard.')})}}{css}</style>
<text x="0" y="{ty}" font-family="F,serif" font-size="{fs}" fill="{ink}">theclancyjack</text><text x="1" y="{ty+28}" font-family="I,serif" font-size="21" fill="{mut}">Tech and music bastard.</text>
<path d="M0 {base}H{W}" stroke="{ink}" stroke-width="1.5"/>{cat}</svg>''')
def days(th,W,name):
    ink,mut,line,acc=TH[th];ws=sorted(D['works'],key=lambda w:w['open']);small=W<500;L=0 if small else 190;R=70;RH=46 if small else 32;top=26;H=top+RH*len(ws)+6
    first=dt.date.fromisoformat(ws[0]['open'])-dt.timedelta(days=1);n=max((TODAY-first).days,7);x=lambda d:L+6+(dt.date.fromisoformat(d)-first).days/n*(W-L-R-12) if isinstance(d,str) else L+6+(d-first).days/n*(W-L-R-12)
    o=[];step=1 if n<=(8 if small else 14) else max(1,round(n/(4 if small else 8)))
    if small and n<=8:step=2
    for i in range(0,n+1,step):
        d=first+dt.timedelta(days=i);o.append(f'<text x="{x(d):.1f}" y="12" text-anchor="{"start" if i==0 and small else "middle"}" fill="{mut}" font-size="12">{d.strftime("%b")} {d.day}</text><path d="M{x(d):.1f} 20V{H}" stroke="{line}" stroke-width="1"/>')
    for k,w in enumerate(ws):
        y=top+RH*k+(32 if small else 18);a=x(w['open']);z=x(TODAY);c={}
        for d in w['days']:c[d]=c.get(d,0)+1
        o.append(f'<text x="0" y="{y-13 if small else y+5}" fill="{ink}" font-size="14" font-weight="600">{w["name"]}</text><path d="M{a:.1f} {y}H{z:.1f}" stroke="{acc}" stroke-width="5" stroke-linecap="round" opacity=".38"/>')
        o.append(f'<circle cx="{a:.1f}" cy="{y}" r="5.5" fill="{acc}"/>')
        q=(TODAY-dt.date.fromisoformat(w['open'])).days;o.append(f'<text x="{W}" y="{y+5}" text-anchor="end" fill="{ink}" font-size="14">{q} day{"" if q==1 else "s"}</text>')
    alt='Days online. '+', '.join(f"{w['name']} since {w['open']}" for w in ws)
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif">{"".join(o)}</svg>')
for th in TH:
    head(th,860,f'head-{th}.svg');head(th,390,f'head-{th}-phone.svg');days(th,860,f'days-{th}.svg');days(th,390,f'days-{th}-phone.svg')
print('today',TODAY,'last update',last,'awake',AWAKE)
