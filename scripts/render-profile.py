"""Render animated, script-free SVG assets. Public GitHub contribution data only."""
from datetime import date, timedelta
from html.parser import HTMLParser
from html import escape
from pathlib import Path
import json, math, os, sys, urllib.request
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
USER = "icymust"
def shade(hex, k):
    r,g,b=(int(hex[i:i+2],16) for i in (1,3,5))
    return '#'+''.join(f'{max(0,min(255,round(x*k))):02x}' for x in (r,g,b))
def poly(pts, color):
    return '<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)+'" fill="'+color+'"/>'
DUCK=[
(-1.5,-1.1,.55,2.85,2.3,1.65,"#edaa28"),
(-1.25,-1.02,2.12,2.48,2.15,.38,"#ffd35b"),
(-1.3,-1.51,1.05,1.8,.42,.98,"#f5b936"),
(-1.3,1.01,1.05,1.8,.42,.98,"#f5b936"),
(-2.13,-.65,1.4,.81,1.3,.65,"#f3bb42"),
(-2.3,-.4,1.78,.48,.8,.52,"#ffd25b"),
(.36,-.72,2.15,1.05,1.44,.95,"#f6bc35"),
(.42,-.79,2.85,1.42,1.58,1.42,"#ffd45b"),
(.64,-.65,4.27,.98,1.3,.16,"#ffe38b"),
(1.74,-.48,3.02,.85,.96,.34,"#ff791e"),
(1.95,-.48,2.89,.64,.96,.13,"#d64e0d"),
(1.41,-.84,3.65,.26,.075,.31,"#33231a"),
(1.41,.79,3.65,.26,.075,.31,"#33231a"),
(1.47,-.885,3.82,.09,.03,.09,"#fff5dd"),
(1.47,.855,3.82,.09,.03,.09,"#fff5dd"),
(.28,-.92,.22,1.12,.66,.33,"#f8791b"),
(.28,.26,.22,1.12,.66,.33,"#f8791b")]
PLINTH=[(-2.7,-2.4,-.87,5.4,4.8,.5,"#272c34"),(-2.73,-2.43,-.37,5.46,4.86,.07,"#ef7817"),(-2.63,-2.33,-.30,5.26,4.66,.18,"#37312a")]
def model(boxes,cx,cy,scale,angle=.68):
    cs,sn=math.cos(angle),math.sin(angle)
    def p(x,y,z):
        u,v=x*cs-y*sn,x*sn+y*cs
        return cx+u*scale,cy+v*scale*.51-z*scale*.86,v,z
    sides=[((4,5,6,7),(0,0,1),1.08),((0,1,5,4),(0,-1,0),.72),((1,2,6,5),(1,0,0),.94),((2,3,7,6),(0,1,0),.81),((3,0,4,7),(-1,0,0),.62)]
    faces=[]
    for x,y,z,a,b,c,col in boxes:
        vs=[p(*q) for q in [(x,y,z),(x+a,y,z),(x+a,y+b,z),(x,y+b,z),(x,y,z+c),(x+a,y,z+c),(x+a,y+b,z+c),(x,y+b,z+c)]]
        for ids,n,k in sides:
            if n[0]*sn+n[1]*cs+n[2]*.59<=0: continue
            pts=[vs[i] for i in ids]
            dep=sum(v*.86+z*.51 for _,_,v,z in pts)/4
            faces.append((dep,poly([(x,y) for x,y,_,_ in pts],shade(col,k))))
    return ''.join(s for _,s in sorted(faces,key=lambda v:v[0]))
def svg(body,w,h,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(title)}</title>{body}</svg>\n'
def header():
    roles=["Software Engineer","Full-Stack Developer","Systems & Networking"]
    r=[]
    for i,t in enumerate(roles):
        # Discrete opacity frames, no browser JS.
        values=";".join("1" if v==i else "0" for v in [0,1,2,0])
        r.append(f'<text x="37" y="196" fill="#ff9a44" font-size="20" font-family="monospace" opacity="{1 if i==0 else 0}">{escape(t)}<animate attributeName="opacity" values="{values}" keyTimes="0;0.333333;0.666667;1" calcMode="discrete" dur="9s" repeatCount="indefinite"/></text>')
    art=model(PLINTH,710,207,44)+ '<ellipse cx="710" cy="203" rx="68" ry="18" fill="#100e0a" opacity=".55"/><g>'+model(DUCK,710,207,44)+'<animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="3s" repeatCount="indefinite"/></g>'
    cubes=''
    for i,(x,y) in enumerate([(550,85),(850,80),(570,209),(864,188)]):
        cubes+=f'<g>{model([(0,0,0,1,1,1,"#ff9a44")],x,y,8)}<animateTransform attributeName="transform" type="translate" values="0 0;0 {-9+i};0 0" dur="{3+i*.45}s" repeatCount="indefinite"/></g>'
    body='''<defs><radialGradient id="bg" cx="78%" cy="52%" r="76%"><stop offset="0" stop-color="#40200e"/><stop offset=".48" stop-color="#1b1717"/><stop offset="1" stop-color="#0d1117"/></radialGradient><pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" stroke="#82512b" opacity=".18" fill="none"/></pattern></defs><rect x=".5" y=".5" width="919" height="299" rx="12" fill="url(#bg)" stroke="#38312a"/><rect x="460" width="460" height="300" rx="12" fill="url(#grid)"/><g font-family="Arial,Helvetica,sans-serif"><text x="37" y="48" fill="#ff9a44" font-size="13" font-weight="bold" letter-spacing="2.5">HELLO, WORLD!</text><text x="32" y="101" font-size="52" fill="#f0f3f6" font-weight="bold">Martin</text><text x="32" y="155" font-size="52" fill="#ffa04e" font-weight="bold">Mustonen.</text><text x="37" y="233" fill="#b2bac4" font-size="15">Full-stack development, systems programming</text><text x="37" y="254" fill="#b2bac4" font-size="15">and network infrastructure.</text><text x="37" y="276" fill="#a4adb9" font-size="13">Abu Dhabi, UAE</text></g>'''
    body+=''.join(r)+art+cubes
    (ASSETS/"header.svg").write_text(svg(body,920,300,"Martin Mustonen, software engineer, animated voxel duck"),encoding="utf8")
def request(url, data=None, token=None):
    headers={"User-Agent":"icymust-profile-renderer","Accept":"application/json" if data else "text/html"}
    if token: headers["Authorization"]="Bearer "+token
    if data: headers["Content-Type"]="application/json"
    with urllib.request.urlopen(urllib.request.Request(url,data=data,headers=headers),timeout=30) as r: return r.read()
class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__();self.days={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("td","rect") and "data-date" in a and "data-level" in a:
            self.days[a["data-date"]]=int(a["data-level"])
def get_days():
    token=os.environ.get("GITHUB_TOKEN")
    if token:
        q={"query":"query($login:String!){ user(login:$login){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount contributionLevel }}}}}}","variables":{"login":USER}}
        try:
            out=json.loads(request("https://api.github.com/graphql",json.dumps(q).encode(),token))
            cal=out["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            levels={"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
            days={d["date"]:levels[d["contributionLevel"]] for week in cal["weeks"] for d in week["contributionDays"]}
            if len(days)<300: raise ValueError("Incomplete calendar")
            return days,cal["totalContributions"]
        except Exception as e: print("GraphQL unavailable; using published contribution levels:",type(e).__name__,file=sys.stderr)
    parser=CalendarParser()
    parser.feed(request(f"https://github.com/users/{USER}/contributions").decode())
    if len(parser.days)<300: raise RuntimeError("Public calendar unavailable or changed; retaining existing asset.")
    return parser.days,None
def graph(days,total):
    dates=sorted(date.fromisoformat(d) for d in days)
    end=dates[-1]; start=end-timedelta(days=(end.weekday()+1)%7+51*7)
    palette=["#242c36","#623616","#a64d12","#ed791c","#ffb44a"]
    scale=15.4; ox=104; oy=68
    def p(i,j,z): return ox+(i-j*.79)*scale,oy+(i*.10+j*.51)*scale-z*scale*.86
    cells=[]
    for i in range(52):
        for j in range(7):
            d=start+timedelta(days=i*7+j)
            if d.isoformat() in days: cells.append((i,j,days[d.isoformat()],d))
    parts=['<rect x=".5" y=".5" width="919" height="249" rx="10" fill="#11161d" stroke="#30363d"/>',
           '<text x="20" y="26" fill="#f0f3f6" font-family="Arial,sans-serif" font-size="17" font-weight="bold">Contribution world</text>',
           f'<text x="20" y="46" fill="#a5adb8" font-family="Arial,sans-serif" font-size="12">{escape(str(total)+" contributions in the last year" if total is not None else "Public GitHub activity · contribution intensity")}</text>']
    for i,j,v,d in sorted(cells,key=lambda x:x[0]*.1+x[1]*.51):
        z=.12+v*.42
        a,b,c,e=p(i,j,z),p(i+.88,j,z),p(i,j+.88,z),p(i+.88,j+.88,z)
        bg,cg,eg=p(i+.88,j,0),p(i,j+.88,0),p(i+.88,j+.88,0)
        parts.append(f'<g><title>{d.isoformat()} | contribution level {v}/4</title>'+poly([c,e,eg,cg],shade(palette[v],.67))+poly([b,e,eg,bg],shade(palette[v],.84))+poly([a,b,e,c],palette[v])+'</g>')
    # Duck moves along the same data landscape, above the actual height of each column.
    walk=[(i,j,v) for i,j,v,d in cells if j==3]
    if walk:
        points=[p(i+.44,j+.44,.12+v*.42) for i,j,v in walk]
        motion=';'.join(f'{x:.2f} {y:.2f}' for x,y in points)
        parts.append(f'<g transform="translate({points[0][0]:.2f} {points[0][1]:.2f})">'+model(DUCK,0,-1,3.5)+f'<animateTransform attributeName="transform" type="translate" values="{motion}" calcMode="linear" dur="28s" repeatCount="indefinite"/></g>')
    parts.append(f'<text x="20" y="232" fill="#a5adb8" font-family="Arial,sans-serif" font-size="11">GitHub public calendar · {start.isoformat()} to {end.isoformat()}</text>')
    for idx,col in enumerate(palette): parts.append(f'<rect x="{805+idx*15}" y="221" width="12" height="12" rx="2" fill="{col}"/>')
    return svg(''.join(parts),920,250,"Animated 3D GitHub public contribution calendar")
if __name__=="__main__":
    header()
    if "--header-only" not in sys.argv:
        days,total=get_days()
        (ASSETS/"contributions.svg").write_text(graph(days,total),encoding="utf8")
