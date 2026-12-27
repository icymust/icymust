"""Build self-contained animated GIFs from the profile's own SVGs."""
from pathlib import Path
from xml.etree import ElementTree as ET
import math, re
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
def tag(e): return e.tag.rsplit('}',1)[-1]
def color(v):
    if v and v not in ('none','transparent') and not v.startswith('url('):
        return v
    return None
def translate(e):
    if 'transform' not in e.attrib: return (0.,0.)
    vals=re.findall(r'[-+]?[0-9]*\.?[0-9]+',e.attrib['transform'])
    return tuple(map(float,(vals+['0','0'])[:2]))
def animate(e,t,base):
    a=next((c for c in e if tag(c)=='animateTransform'),None)
    if a is None: return base
    vals=[tuple(map(float,v.split())) for v in a.attrib['values'].split(';')]
    duration=float(a.attrib['dur'].rstrip('s')); f=(t%duration)/duration*(len(vals)-1)
    i=min(len(vals)-2,int(f)); frac=f-i
    return tuple(vals[i][j]*(1-frac)+vals[i+1][j]*frac for j in range(2))
def font(e):
    fam=e.get('font-family',''); weight=e.get('font-weight','')
    base='DejaVuSansMono' if 'monospace' in fam else 'DejaVuSans'
    if weight=='bold': base+='-Bold'
    return ImageFont.truetype(base+'.ttf', round(float(e.get('font-size',14))))
def paint(e,draw,t,offset=(0,0)):
    kind=tag(e)
    if kind in ('defs','title','animate','animateTransform','path'):return
    ox,oy=offset
    dx,dy=animate(e,t,translate(e)); ox+=dx;oy+=dy
    a=next((c for c in e if tag(c)=='animate'),None)
    if a is not None and a.get('attributeName')=='opacity':
        duration=float(a.get('dur').rstrip('s')); phase=(t%duration)/duration
        key=list(map(float,a.get('keyTimes').split(';')))
        vals=a.get('values').split(';')
        i=max(i for i,k in enumerate(key) if k<=phase)
        if float(vals[i])==0:return
    elif float(e.get('opacity',1))==0:return
    n=lambda key,default=0: float(e.get(key,default))
    fill=color(e.get('fill','#000000')); stroke=color(e.get('stroke'))
    if kind=='polygon' and fill:
        coords=[tuple(map(float,p.split(','))) for p in e.get('points').split()]
        draw.polygon([(x+ox,y+oy) for x,y in coords],fill=fill)
    elif kind=='rect' and (fill or stroke):
        x=n('x')+ox;y=n('y')+oy; w=n('width');h=n('height')
        draw.rounded_rectangle((x,y,x+w,y+h),radius=n('rx'),fill=fill,outline=stroke)
    elif kind=='ellipse' and fill:
        x=n('cx')+ox;y=n('cy')+oy
        draw.ellipse((x-n('rx'),y-n('ry'),x+n('rx'),y+n('ry')),fill=fill)
    elif kind=='text' and fill:
        anchor='ms' if e.get('text-anchor')=='middle' else 'ls'
        draw.text((n('x')+ox,n('y')+oy),e.text or '',font=font(e),fill=fill,anchor=anchor)
    for child in e:paint(child,draw,t,(ox,oy))
def background(w,h,header):
    img=Image.new('RGB',(w,h),'#11161d')
    if header:
        # Same warm radial lighting as the SVG, pre-rendered into the frame.
        pix=img.load()
        for y in range(h):
            for x in range(w):
                d=math.sqrt(((x-w*.78)/(w*.7))**2+((y-h*.52)/(h*.8))**2)
                q=max(0,1-d)
                pix[x,y]=(round(13+51*q*q),round(17+15*q*q),round(23-9*q*q))
        d=ImageDraw.Draw(img)
        for x in range(480,w,32): d.line((x,0,x,h), fill='#292019',width=1)
        for y in range(0,h,32): d.line((460,y,w,y),fill='#292019',width=1)
    return img
def render(path,out,header=False):
    root=ET.parse(path).getroot()
    w,h=round(float(root.get('width'))),round(float(root.get('height')))
    bg=background(w,h,header)
    count=60 if header else 112
    interval=150 if header else 250
    frames=[]
    for i in range(count):
        im=bg.copy()
        paint(root,ImageDraw.Draw(im),i*interval/1000)
        frames.append(im)
    # Fixed palette across frames reduces flicker and file size.
    pal=frames[0].quantize(colors=192)
    frames=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=interval,loop=0,optimize=True,disposal=1)
    with Image.open(out) as im:print(out.name,im.size,im.n_frames,out.stat().st_size)
if __name__=='__main__':
    render(ASSETS/'header.svg',ASSETS/'header.gif',True)
    render(ASSETS/'contributions.svg',ASSETS/'contributions.gif')
