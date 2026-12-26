"""Dibuja la pantalla de inicio y la deja lista en assets/splash.npz, que es lo que usa build.py.

Solo hace falta para cambiar el dibujo. Necesita Pillow y la letra Arial Black de Windows.
Uso: python tools/splash_art.py [vista.png]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import gfx

W, H, S = 256, 224, 4
F = "C:/Windows/Fonts/"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "splash.npz")


def bottle(h, ang, glass=((14,12,22),(70,66,96),(150,146,190))):
    """Botella del icono, h pixeles de alto, girada ang grados en sentido horario."""
    k=h*S/480; im=Image.new('RGBA',(int(480*k),int(480*k)))
    a=np.zeros((480,480,4),float); y,x=np.mgrid[0:480,0:480]; cx=240
    def half(yy):
        return np.where(yy<100,28,np.where(yy<130,30,np.where(yy<175,30+(yy-130)*42/45.,72)))
    r=half(y); r=np.where(y>462,72-np.maximum(y-462,0)**1.6/7,r); d=(x-cx)/np.maximum(r,1); inside=(abs(d)<=1)&(y>=2)&(y<478)
    g=np.array(glass,float); t=np.clip(1-abs(d+.62)/.16,0,1)+.7*np.clip(1-abs(d-.74)/.12,0,1)
    body=g[0]+(g[2]-g[0])*np.clip(t,0,1)[...,None]
    gold=np.array([120,60,8.])+np.array([135,150,110.])*np.clip(1-abs(d+.35)/.55,0,1)[...,None]
    gold=np.where(((y<40)&(y%9<3))[...,None],gold*.55,gold)
    c=np.where((y<104)[...,None],gold,body); a[...,:3]=c; a[...,3]=inside*255
    e=((x-cx)/46)**2+((y-315)/70)**2
    a[(e<1.0)&(e>.88)]=[232,170,70,255]; a[e<=.88]=[10,8,14,255]
    im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA'); dr=ImageDraw.Draw(im)
    dr.polygon([(240,258),(252,285),(248,300),(262,322),(270,308),(278,335),(268,362),(258,345),(246,330),(240,345),(232,330),(220,345),(212,364),(202,338),(214,312),(222,322),(232,300),(228,282)],fill=(240,150,40,255))
    dr.polygon([(240,285),(246,305),(240,325),(232,308)],fill=(255,210,90,255))
    im=im.resize((int(480*k),)*2,Image.LANCZOS)
    return im.rotate(-ang,expand=True,resample=Image.BICUBIC)
def put(im,b,cx,cy,ring=None,glow=None):
    L=Image.new('RGBA',(W*S,H*S))
    if glow:
        g=Image.new('RGBA',L.size); g.paste(Image.new('RGBA',b.size,glow+(255,)),(int(cx*S-b.width/2),int(cy*S-b.height/2)),b.split()[3]); L.alpha_composite(g.filter(ImageFilter.MaxFilter(9)))
    L.alpha_composite(b,(max(0,int(cx*S-b.width/2)),max(0,int(cy*S-b.height/2)))) if cx*S-b.width/2>=0 and cy*S-b.height/2>=0 else L.paste(b,(int(cx*S-b.width/2),int(cy*S-b.height/2)),b)
    s=L.resize((W,H),Image.BOX); a=s.split()[3].point(lambda v:255 if v>110 else 0); s.putalpha(a)
    q=Image.new('RGB',(W,H)); q.paste(s.convert('RGB'),(0,0),a); im.paste(q,(0,0),a)
def logo(im,text,xy,size,top,bot,edge=(10,8,20),font='ariblk.ttf',shear=0,anchor='l',depth=2,hi=(255,255,255)):
    f=ImageFont.truetype(F+font,size); x0,y0,x1,y1=f.getbbox(text); m=Image.new('1',(x1-x0+40,y1-y0+12)); d=ImageDraw.Draw(m); d.fontmode='1'; d.text((16-x0,6-y0),text,font=f,fill=1); m=m.convert('L')
    if shear: m=m.transform(m.size,Image.AFFINE,(1,shear,-shear*m.height/2,0,1,0))
    w=x1-x0; X=xy[0]-16-(w//2 if anchor=='c' else w if anchor=='r' else 0); Y=xy[1]-6
    big=m.filter(ImageFilter.MaxFilter(3))
    for k in range(depth,-1,-1): im.paste(edge,(X+k,Y+k),big)
    n=np.linspace(0,1,m.height)[:,None,None]; g=np.array(top)*(1-n)+np.array(bot)*n; g=np.round(np.broadcast_to(g,(m.height,m.width,3))/20)*20
    im.paste(Image.fromarray(g.clip(0,255).astype('uint8')),(X,Y),m)
    up=ImageChops.subtract(m,ImageChops.offset(m,0,1)); im.paste(hi,(X,Y),up)
def small(im,text,x,y,col,sh=(0,0,0),anchor='l',k=1):
    f=gfx.FONT if hasattr(gfx,'FONT') else None
    w=len(text)*6*k; x=x-(w//2 if anchor=='c' else w if anchor=='r' else 0)
    for pas,c in ((1,sh),(0,col)):
        for i,ch in enumerate(text):
            g=glyph(ch)
            for yy in range(7):
                for xx in range(5):
                    if g[yy][xx]: ImageDraw.Draw(im).rectangle((x+i*6*k+xx*k+pas,y+yy*k+pas,x+i*6*k+xx*k+pas+k-1,y+yy*k+pas+k-1),fill=c)
FT="".join(gfx.F)
def glyph(ch):
    i=ord(ch)-32; b=[int(FT[i*10+j*2:i*10+j*2+2],16) for j in range(5)]
    return [[b[x]>>y&1 for x in range(5)] for y in range(7)]
def grad(stops):
    y=np.arange(H); a=np.stack([np.interp(y,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],1); a=np.round(a/10)*10
    return Image.fromarray(np.broadcast_to(a[:,None],(H,W,3)).astype('uint8').copy())


def draw():
    im = grad([(0, (4, 16, 30)), (224, (6, 50, 60))])
    put(im, bottle(150, 118), 92, 62, None, (60, 150, 160))
    logo(im, "BOTTLE", (12, 116), 30, (255, 255, 255), (110, 240, 220))
    logo(im, "BEATS", (12, 147), 30, (255, 255, 255), (110, 240, 220))
    small(im, "SNES EDITION", 14, 183, (250, 220, 60))
    small(im, "DANUBIO RODRIGUEZ", 14, 200, (255, 255, 255))
    small(im, "2026", 14, 211, (250, 220, 60))
    return im


def reduce(im):
    """8 paletas de 15 colores: agrupa los tiles y ajusta cada grupo, como k-medias."""
    a = np.asarray(im).astype(int) >> 3
    t = a.reshape(28, 8, 32, 8, 3).transpose(0, 2, 1, 3, 4).reshape(896, 64, 3)
    rng = np.random.default_rng(1)

    def fit(px):
        c, n = np.unique(px, axis=0, return_counts=True)
        if len(c) <= 15:
            return np.vstack([c, np.repeat(c[:1], 15 - len(c), 0)])
        m = c[np.argsort(-n)[:15]].astype(float)
        for _ in range(12):
            k = ((c[:, None] - m) ** 2).sum(2).argmin(1)
            for q in range(15):
                if (k == q).any():
                    m[q] = (c[k == q] * n[k == q][:, None]).sum(0) / n[k == q].sum()
        return np.round(m).astype(int)

    best = None
    for _ in range(4):
        who = t.mean(1) @ rng.normal(size=3)
        who = np.argsort(np.argsort(who + t.std((1, 2)) * rng.normal() * 3)) * 8 // 896
        for _ in range(14):
            pal = [fit(t[who == p].reshape(-1, 3)) if (who == p).any() else np.zeros((15, 3), int) for p in range(8)]
            err = np.stack([((t[:, :, None] - p) ** 2).sum(3).min(2).sum(1) for p in pal])
            who = err.argmin(0)
        e = err.min(0).sum()
        if best is None or e < best[0]:
            best = e, pal, who
    e, pal, who = best
    pix = np.stack([((t[i][:, None] - pal[who[i]]) ** 2).sum(2).argmin(1) + 1 for i in range(896)])
    print("error medio por punto:", round(e / 57344, 3))
    return pix.astype("u1"), who.astype("u1"), np.array(pal, "u1")


if __name__ == "__main__":
    im = draw()
    pix, who, pal = reduce(im)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    np.savez_compressed(OUT, pix=pix, who=who, pal=pal)
    if len(sys.argv) > 1:
        im.save(sys.argv[1])
