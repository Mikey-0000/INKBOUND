from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
import glob, random, math
K=2   # supersampled pixels per drawing unit
OFF=90  # margin around the figure, in drawing units
def paper():
    random.seed(4); S=1400
    im=Image.new('RGB',(S,S),(247,237,208)); d=ImageDraw.Draw(im,'RGBA')
    for _ in range(16000): d.point((random.random()*S,random.random()*S),fill=(150,125,80,random.randint(30,100)))
    y=14
    while y<S:
        x=random.randint(0,40)
        while x<S:
            w=random.randint(30,90); ph=random.random()*6
            d.line([(x+i+2.5*math.sin(i*.4+ph), y+(11 if random.random()<.05 else 5)*math.sin(i*.33+ph)) for i in range(w)],fill=(122,96,60,135),width=2)
            x+=w+random.randint(12,22)
        y+=random.randint(30,38)
    return im
PAPER=paper()
W,H=510,510
class Fig:
    def __init__(s): s.im=Image.new('RGBA',(W*K,H*K)); random.seed(9)
    def P(s,pts): return [((x+OFF)*K,(y+OFF)*K) for x,y in pts]
    def facet(s,pts,tone=1.0,col=None,line=(150,128,86,230)):
        p=s.P(pts)
        bb=(max(0,int(min(x for x,y in p))),max(0,int(min(y for x,y in p))),min(s.im.width,int(max(x for x,y in p))+2),min(s.im.height,int(max(y for x,y in p))+2))
        if bb[2]<=bb[0] or bb[3]<=bb[1]: return
        w,h=bb[2]-bb[0],bb[3]-bb[1]
        s.n=getattr(s,'n',0)+1
        if col: tex=Image.new('RGB',(w,h),col)
        else:
            ang=math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]); c,q=math.cos(ang),math.sin(ang)
            ou,ov=500+(s.n*137)%300, 500+(s.n*211)%300
            dx,dy=bb[0]-p[0][0],bb[1]-p[0][1]
            tex=PAPER.transform((w,h),Image.AFFINE,(c,q,ou+c*dx+q*dy,-q,c,ov-q*dx+c*dy),resample=Image.BICUBIC,fillcolor=(247,237,208))
        tex=tex.point(lambda v:int(min(255,v*tone)))
        # gentle falloff across each fold
        g=Image.linear_gradient('L').rotate(random.choice((0,90,180,270))).resize((w,h)).point(lambda v:232+v*23//255)
        tex=ImageChops.multiply(tex,Image.merge('RGB',(g,g,g)))
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).polygon([(x-bb[0],y-bb[1]) for x,y in p],fill=255); s.im.paste(tex,bb[:2],m)
        ImageDraw.Draw(s.im).line(p+[p[0]],fill=line,width=max(2,K*2//3),joint='curve')
    def limb(s,a,b,wm,w0=3,w1=3,mid=.34,dim=1.0):
        ax,ay=a; bx,by=b; L=math.hypot(bx-ax,by-ay) or 1; nx,ny=-(by-ay)/L,(bx-ax)/L
        mx,my=ax+(bx-ax)*mid,ay+(by-ay)*mid
        A=(ax+nx*w0,ay+ny*w0); A2=(ax-nx*w0,ay-ny*w0); B=(bx+nx*w1,by+ny*w1); B2=(bx-nx*w1,by-ny*w1)
        M=(mx+nx*wm,my+ny*wm); M2=(mx-nx*wm,my-ny*wm)
        s.facet([A,M,B,(bx,by),(mx,my),(ax,ay)],1.02*dim); s.facet([(ax,ay),(mx,my),(bx,by),B2,M2,A2],.85*dim)
    def point(s,a,tip,w,dim=1.0): s.limb(a,tip,w,w*.55,.3,.32,dim)
    def flat(s,pts,col): s.facet(pts,1,col,line=tuple(int(c*.7) for c in col)+(255,))
def add(a,b): return (a[0]+b[0],a[1]+b[1])
def figure(p):
    f=Fig(); hx,hy=p['hip']; lean=p.get('lean',0)
    def U(x,y):  # upper body, given in concept coords about the hip (150,218)
        dx,dy=x-150,y-218; c,s_=math.cos(lean),math.sin(lean)
        return (hx+dx*c-dy*s_, hy+dx*s_+dy*c)
    sh_n,sh_f=U(126,134),U(168,134)
    def arm(sh,el,wr,tip,dim):
        f.limb(sh,el,11,6,5,dim=dim); f.limb(el,wr,8,5,3,dim=dim); f.point(wr,tip,8,dim)
    def leg(off,kn,an,toe,dim):
        f.limb(add((hx,hy),off),kn,17,11,6,dim=dim); f.limb(kn,an,11,7,3,dim=dim); f.point(an,toe,9,dim)
    def wing(sh,el,wr,dim,drop):
        tip=(wr[0]+(wr[0]-el[0])*.45,wr[1]+(wr[1]-el[1])*.45); base=U(160,192)
        def mix(u,v,t,fall): return (u[0]+(v[0]-u[0])*t, u[1]+(v[1]-u[1])*t+fall)
        e1=mix(tip,base,.34,26+drop); e2=mix(tip,base,.68,30+drop)
        f.facet([sh,el,base],.97*dim); f.facet([el,e2,base],.88*dim); f.facet([el,wr,e2],1.02*dim)
        f.facet([wr,e1,e2],.90*dim); f.facet([wr,tip,e1],1.04*dim)
    if p.get('wings'): wing(sh_f,p['el1'],p['wr1'],.8,26)
    else: arm(sh_f,p['el1'],p['wr1'],p['tip1'],.86)
    leg((10,3),p['kn1'],p['an1'],p['toe1'],.86)
    # ribbon
    base=U(160,104)
    for off,pts,col in ((8,p['rib'],(150,14,20)),(0,p['rib'],(218,42,38))):
        up=[add(base,(x,y+off*(1+i*.5)-6+i*1.0)) for i,(x,y) in enumerate(pts)]
        dn=[add(base,(x,y+off*(1+i*.5)+7+i*2.2)) for i,(x,y) in enumerate(pts)]
        end=up[-1],dn[-1]; notch=((end[0][0]+end[1][0])/2-18,(end[0][1]+end[1][1])/2)
        f.flat(up+[notch]+dn[::-1],col)
    leg((-7,0),p['kn0'],p['an0'],p['toe0'],1.0)
    # torso
    f.facet([U(128,126),U(150,120),U(146,160),U(130,158)],1.04); f.facet([U(150,120),U(172,128),U(164,162),U(146,160)],.88)
    f.facet([U(130,158),U(146,160),U(143,190),U(136,186)],.97); f.facet([U(146,160),U(164,162),U(160,188),U(143,190)],.84)
    # skirt folds
    f.facet([U(136,186),U(150,190),U(146,232),U(122,226)],1.04); f.facet([U(150,190),U(160,188),U(178,218),U(146,232)],.87)
    f.facet([U(150,190),U(163,232),U(146,232)],.95)
    # neck and head, facing left
    f.facet([U(144,82),U(153,80),U(158,120),U(143,121)],.9)
    t=p.get('tilt',0); c,s_=math.cos(t),math.sin(t); o=U(150,86)
    def Hd(x,y):
        dx,dy=x-150,y-86; return (o[0]+dx*c-dy*s_,o[1]+dx*s_+dy*c)
    f.facet([Hd(143,46),Hd(108,16),Hd(148,36),Hd(154,46)],.93)          # upper spike
    f.facet([Hd(150,40),Hd(190,10),Hd(172,52)],.86); f.facet([Hd(190,10),Hd(178,68),Hd(172,52)],.76)
    f.facet([Hd(150,40),Hd(172,52),Hd(150,68),Hd(132,54)],1.06)
    f.facet([Hd(172,52),Hd(178,68),Hd(160,88),Hd(150,68)],.9)
    f.facet([Hd(132,54),Hd(150,68),Hd(112,54)],1.0); f.facet([Hd(112,54),Hd(150,68),Hd(160,88),Hd(142,82)],.83)
    ex,ey=Hd(149,56); d=ImageDraw.Draw(f.im)
    def dot(x,y,r,col): X,Y=(x+OFF)*K,(y+OFF)*K; d.ellipse([X-r*K,Y-r*K,X+r*K,Y+r*K],fill=col)
    if p.get('blink'): d.line(f.P([(ex-6,ey),(ex+6,ey+1)]),fill=(22,30,96,255),width=3*K)
    else: dot(ex,ey,6,(22,30,96,255)); dot(ex-2,ey-2,1.9,(205,215,255,255))
    # scarf wrap
    f.flat([U(130,100),U(152,108),U(170,98),U(174,110),U(152,124),U(128,112)],(204,32,32))
    f.flat([U(128,112),U(152,124),U(174,110),U(166,128),U(146,132),U(132,124)],(160,16,24))
    sx,sy=U(137,150)
    f.flat([(sx+r*math.cos(a),sy+r*math.sin(a)) for i in range(18) for a,r in [(i*math.tau/18,11+random.uniform(-1,1.6))]],(166,10,22))
    dot(sx,sy,6,(190,24,34,255))
    if p.get('wings'): wing(sh_n,p['el0'],p['wr0'],1.0,8)
    else: arm(sh_n,p['el0'],p['wr0'],p['tip0'],1.0)
    return f
def rib(*v): return list(v)
FLOW=rib((0,6),(28,14),(56,-2),(84,6),(112,16))
POSES={
 'leap':dict(hip=(150,218),el0=(84,122),wr0=(76,66),tip0=(58,28),el1=(206,154),wr1=(232,170),tip1=(256,182),
   kn0=(152,268),an0=(166,292),toe0=(162,320),kn1=(194,264),an1=(214,234),toe1=(244,220),rib=FLOW),
 'stand':dict(hip=(150,218),el0=(112,172),wr0=(108,210),tip0=(105,234),el1=(184,170),wr1=(188,208),tip1=(190,232),
   kn0=(138,262),an0=(142,304),toe0=(120,316),kn1=(164,262),an1=(166,304),toe1=(148,317),rib=rib((0,6),(16,18),(28,40),(42,52),(50,76))),
 'run':dict(hip=(150,214),lean=-.28,tilt=.06,el0=(132,178),wr0=(160,192),tip0=(180,200),el1=(96,150),wr1=(66,138),tip1=(46,126),
   kn0=(104,238),an0=(112,286),toe0=(90,294),kn1=(190,252),an1=(230,248),toe1=(252,236),rib=rib((0,4),(30,-4),(60,6),(90,-6),(122,2))),
 'jump':dict(hip=(150,208),tilt=.12,el0=(92,110),wr0=(80,62),tip0=(68,34),el1=(196,110),wr1=(212,66),tip1=(226,40),
   kn0=(112,242),an0=(144,274),toe0=(134,296),kn1=(188,246),an1=(196,286),toe1=(218,298),rib=rib((0,6),(20,28),(46,36),(62,62),(84,76))),
 'glide':dict(hip=(168,212),lean=-.42,tilt=.22,wings=True,el0=(72,148),wr0=(34,128),el1=(196,92),wr1=(232,62),
   kn0=(196,246),an0=(236,262),toe0=(260,272),kn1=(210,232),an1=(250,240),toe1=(276,246),rib=rib((0,0),(30,-10),(60,-4),(90,-16),(120,-12))),
}
def dart():
    f=Fig()
    f.flat([(206,170),(250,152),(300,158),(262,172),(322,190),(216,184)],(212,38,36))
    f.facet([(40,196),(250,128),(196,188)],1.04); f.facet([(40,196),(196,188),(232,238)],.84)
    f.facet([(40,196),(196,188),(150,208)],.93)
    f.flat([(128,180+11*math.sin(0))]+[(128+11*math.cos(i*math.tau/14),180+11*math.sin(i*math.tau/14)) for i in range(15)],(166,10,22))
    d=ImageDraw.Draw(f.im); d.ellipse([(84+OFF-4)*K,(186+OFF-4)*K,(84+OFF+4)*K,(186+OFF+4)*K],fill=(22,30,96,255))
    for i,y in enumerate((150,205,226)): d.line(f.P([(268+i*8,y),(322+i*6,y)]),fill=(243,232,200,150),width=K*2)
    return f
def envelope():
    f=Fig()
    f.flat([(186,112),(196,60),(212,84),(224,46),(226,100),(204,124)],(212,38,36))
    C=(162,214); T=(162,108); R=(262,214); B=(162,320); L=(62,214)
    f.facet([T,R,C],.9); f.facet([R,B,C],.8); f.facet([B,L,C],.95); f.facet([L,T,C],1.06)
    f.flat([(C[0]+25*math.cos(i*math.tau/18),C[1]+(25+(i%3))*math.sin(i*math.tau/18)) for i in range(18)],(166,10,22))
    f.flat([(C[0]+13*math.cos(i*math.tau/18),C[1]+13*math.sin(i*math.tau/18)) for i in range(18)],(196,26,36))
    d=ImageDraw.Draw(f.im)
    for x in (100,162,224): d.line(f.P([(x,44 if x==162 else 70),(x,80 if x==162 else 106)]),fill=(243,232,200,150),width=K*2)
    return f
