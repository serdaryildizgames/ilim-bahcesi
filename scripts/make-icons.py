# İlim Bahçesi ikonu ve açılış ekranı (PIL, 4x örnekleme)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math
S=4096
NIGHT=(14,27,54)
def radial(size,c0,c1,cx=.5,cy=.42):
    y,x=np.mgrid[0:size,0:size]/size;d=np.clip(np.sqrt((x-cx)**2+(y-cy)**2)/0.75,0,1)[...,None]
    return Image.fromarray((np.array(c0)*(1-d)+np.array(c1)*d).astype('uint8'))
def star8(cx,cy,R,rot=0):
    pts=[]
    for i in range(16):
        a=rot+i*math.pi/8-math.pi/2;r=R if i%2==0 else R*.80
        pts.append((cx+math.cos(a)*r,cy+math.sin(a)*r))
    return pts
def icon():
    im=radial(S,(36,64,118),NIGHT)
    d=ImageDraw.Draw(im)
    c=S/2
    # altın sekiz köşeli yıldız (iki kare)
    for rot,col in [(0,(224,172,72)),(math.pi/4,(224,172,72))]:
        R=S*.40;pts=[(c+math.cos(rot+k*math.pi/2)*R,c+math.sin(rot+k*math.pi/2)*R) for k in range(4)]
        d.polygon(pts,fill=col)
    for rot in (0,math.pi/4):
        R=S*.37;pts=[(c+math.cos(rot+k*math.pi/2)*R,c+math.sin(rot+k*math.pi/2)*R) for k in range(4)]
        d.polygon(pts,fill=(20,36,72))
    # iç turkuaz daire
    r=S*.245
    d.ellipse([c-r,c-r,c+r,c+r],fill=(26,163,154))
    r2=S*.225;d.ellipse([c-r2,c-r2,c+r2,c+r2],fill=(18,46,92))
    # hilal
    hr=S*.115;hx,hy=c-S*.01,c-S*.05
    moon=Image.new('L',(S,S),0);md=ImageDraw.Draw(moon)
    md.ellipse([hx-hr,hy-hr,hx+hr,hy+hr],fill=255)
    md.ellipse([hx-hr+S*.065,hy-hr-S*.03,hx+hr+S*.065,hy+hr-S*.03],fill=0)
    im.paste(Image.new('RGB',(S,S),(246,213,142)),(0,0),moon)
    # küçük yıldız
    sx,sy,sr=c+S*.075,c-S*.10,S*.035
    d.polygon([(sx+math.cos(-math.pi/2+i*math.pi/5)*(sr if i%2==0 else sr*.42),sy+math.sin(-math.pi/2+i*math.pi/5)*(sr if i%2==0 else sr*.42)) for i in range(10)],fill=(246,213,142))
    # açık kitap (ilim) + filiz (bahçe)
    d=ImageDraw.Draw(im)
    bw,by,bh=S*.15,c+S*.115,S*.075
    for m in (-1,1):
        d.polygon([(c,by+S*.012),(c+m*bw,by-S*.012),(c+m*bw,by+bh),(c,by+bh+S*.02)],fill=(247,240,225))
        for k in range(3):
            yy=by+S*.018+k*S*.017
            d.line([(c+m*S*.025,yy+S*.004),(c+m*(bw-S*.025),yy-S*.006)],fill=(200,190,170),width=int(S*.006))
    d.line([(c,by+S*.012),(c,by+bh+S*.02)],fill=(170,150,120),width=int(S*.006))
    # hilali biraz yukarı al: yapılan çizimler zaten üstte
    # parıltı
    hl=Image.new('L',(S,S),0);ImageDraw.Draw(hl).ellipse([c-S*.32,c-S*.40,c+S*.05,c-S*.22],fill=40)
    im.paste(Image.new('RGB',(S,S),(255,255,255)),(0,0),hl.filter(ImageFilter.GaussianBlur(S*.04)))
    return im
ic=icon().resize((1024,1024),Image.LANCZOS)
ic.save('assets/icon-only.png');ic.save('store/icon-1024.png');ic.resize((512,512),Image.LANCZOS).save('store/play-icon-512.png')
fg=icon();mask=Image.new('L',(S,S),0);ImageDraw.Draw(mask).ellipse([S*.08,S*.08,S*.92,S*.92],fill=255)
f=Image.new('RGBA',(S,S),(0,0,0,0));f.paste(fg,(0,0),mask);f=f.resize((676,676),Image.LANCZOS)
f2=Image.new('RGBA',(1024,1024),(0,0,0,0));f2.paste(f,(174,174),f);f2.save('assets/icon-foreground.png')
Image.new('RGB',(1024,1024),NIGHT).save('assets/icon-background.png')
sp=Image.new('RGB',(2732,2732),NIGHT);sm=icon().resize((900,900),Image.LANCZOS);m=Image.new('L',(900,900),0);ImageDraw.Draw(m).ellipse([0,0,900,900],fill=255)
sp.paste(sm,(916,916),m);sp.save('assets/splash.png');sp.save('assets/splash-dark.png')
print('ok')
