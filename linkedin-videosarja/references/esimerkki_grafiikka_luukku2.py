"""Esimerkkigrafiikka: luukku 2, Käsien heiluttelun suhdeluku.

Kymmenen hahmoa ilmestyy, kuusi "puhujaa" (puhekupla) ja neljä "rakentajaa" (</>).
Kun puhutaan suhdeluvusta, näkyy 6/10, ja sitten viisi puhujaa muuttuu kultaisiksi
rakentajiksi, jolloin näkyy "< 1/10 puhuu". Yksi puhuja (minä) jää ja saa renkaan.

Ajat TS, TE, appear, convert ja tekstien ajat ovat valmiin videon sekunteja (0 = T0),
ja ne on ajoitettu dpalign.py:n tuloksesta. Käyttö:
    python3 esimerkki_grafiikka_luukku2.py fr
tekee PNG-sarjan fr/f0000.png..., jonka build.py lisää: "overlay": {"frames": "fr/f%04d.png", "start": 16.6}
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1] if len(sys.argv) > 1 else "fr"; os.makedirs(OUT, exist_ok=True)
W,H=880,700; FPS=30; TS,TE=16.6,36.6
fi=lambda s,w="Regular": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf",s)
F_big=fi(96,"SemiBold"); F_cap=fi(32,"Medium"); F_ic=fi(22,"SemiBold")
GOLD=(212,175,55); WHITE=(236,238,240)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
pos=[(140+150*(i%5),200+190*(i//5)) for i in range(10)]
appear=[16.8+0.12*i for i in range(6)]+[18.0+0.15*i for i in range(4)]
talker0=[True]*6+[False]*4
convert={1:26.0,2:26.25,3:26.5,4:26.75,5:27.0}
def mix(a,b,u): return tuple(int(a[k]+(b[k]-a[k])*u) for k in range(3))
N=int((TE-TS)*FPS)
for f in range(N):
    t=TS+f/FPS; A=max(0,min(1,(t-TS)/0.4,(TE-t)/0.4))
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],radius=28,fill=(17,24,33,int(215*A)))
    for i,(x,y) in enumerate(pos):
        a=A*ease((t-appear[i])/0.35)
        if a<=0: continue
        u=ease((t-convert[i])/0.35) if i in convert else 0.0
        builder=(not talker0[i]) or u>0
        col=WHITE if talker0[i] else GOLD
        if i in convert: col=mix(WHITE,GOLD,u)
        al=int(255*a)
        # self highlight ring for remaining talker 0
        if i==0:
            hl=ease((t-29.5)/0.5)*A
            if hl>0: d.ellipse([x-58,y-62,x+58,y+86],outline=GOLD+(int(200*hl),),width=3)
        d.ellipse([x-24,y-40,x+24,y+8],fill=col+(al,))
        d.rounded_rectangle([x-40,y+16,x+40,y+76],radius=30,fill=col+(al,))
        d.rectangle([x-40,y+50,x+40,y+76],fill=col+(al,))
        # icons
        ta=1-u if talker0[i] else 0
        if ta>0:
            bx,by=x+18,y-78; aa=int(255*a*ta)
            d.rounded_rectangle([bx,by,bx+46,by+30],radius=10,fill=WHITE+(aa,))
            d.polygon([(bx+8,by+28),(bx+4,by+40),(bx+18,by+28)],fill=WHITE+(aa,))
            for k in range(3): d.ellipse([bx+10+k*10,by+13,bx+15+k*10,by+18],fill=(17,24,33,aa))
        ba=u if talker0[i] else 1
        if ba>0:
            aa=int(255*a*ba); txt="</>"; tw=d.textlength(txt,font=F_ic)
            d.text((x-tw/2,y-76),txt,font=F_ic,fill=GOLD+(aa,))
    # ratio label
    r1=ease((t-22.3)/0.4)*A*(1-ease((t-25.85)/0.3))
    r2=ease((t-27.1)/0.4)*A
    for txt,ra in (("6/10",r1),("< 1/10",r2)):
        if ra<=0: continue
        tw=d.textlength(txt,font=F_big); cw=d.textlength("puhuu",font=F_cap)
        x0=(W-(tw+20+cw))/2
        d.text((x0,555),txt,font=F_big,fill=(255,255,255,int(255*ra)))
        d.text((x0+tw+20,600),"puhuu",font=F_cap,fill=(255,255,255,int(200*ra)))
    im.save(f"{OUT}/f{f:04d}.png")
print(N)
