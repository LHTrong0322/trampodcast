import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R='/home/claude/trampodcast/'
W,H=1920,1080
F=lambda n,s: ImageFont.truetype(R+'fonts/'+n,s)
YEL=(255,204,0); RED=(220,38,38); WHITE=(255,255,255); INK=(15,17,26)
def bg(p,dark=0.75,blur=0):
    im=Image.open(R+p).convert('RGB').resize((W,H))
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(im).enhance(dark).convert('RGBA')
def prop(name,h):
    im=Image.open(R+'assets/kit/props/'+name+'.png').convert('RGBA')
    bb=im.getbbox(); im=im.crop(bb)
    r=h/im.height; return im.resize((int(im.width*r),h),Image.LANCZOS)
def paste(base,im,x,y,glow=None):
    if glow:
        a=im.split()[3].point(lambda v:255 if v>140 else 0).filter(ImageFilter.GaussianBlur(18))
        g=Image.new('RGBA',im.size,glow+(0,)); g.putalpha(a.point(lambda v:min(255,int(v*1.6))))
        base.alpha_composite(g,(x,y))
    base.alpha_composite(im,(x,y))
def text(d,xy,s,font,fill,stroke=10,sfill=INK,anchor='mm'):
    d.text(xy,s,font=font,fill=fill,stroke_width=stroke,stroke_fill=sfill,anchor=anchor)
def pill(base,cx,cy,s,font,fill=RED):
    d=ImageDraw.Draw(base); bb=d.textbbox((0,0),s,font=font)
    w=bb[2]-bb[0]+110; h=bb[3]-bb[1]+70
    d.rounded_rectangle([cx-w//2-6,cy-h//2-6,cx+w//2+6,cy+h//2+6],radius=h//2+6,fill=WHITE)
    d.rounded_rectangle([cx-w//2,cy-h//2,cx+w//2,cy+h//2],radius=h//2,fill=fill)
    text(d,(cx,cy),s,font,WHITE,stroke=4,sfill=(120,10,10))
def brand(base):
    d=ImageDraw.Draw(base); d.text((50,1035),'SMART PENGUIN INSIGHTS',font=F('BeVietnamPro-ExtraBold.ttf',38),fill=(235,235,240),anchor='lm',stroke_width=3,stroke_fill=INK)
def vsdot(base,cx,cy):
    d=ImageDraw.Draw(base); d.ellipse([cx-62,cy-62,cx+62,cy+62],fill=WHITE); d.ellipse([cx-54,cy-54,cx+54,cy+54],fill=(232,64,64))
    text(d,(cx,cy+2),'VS',F('BeVietnamPro-ExtraBold.ttf',52),WHITE,stroke=0)

# Mẫu A (22/12 lần 3, Trọng: "trình bày text chưa đẹp"): bố cục 3 tầng gọn mắt.
# Tầng 1: câu hỏi giữa trên. Tầng 2: 2 khối chữ cùng cỡ, cùng hàng, mỗi bên 1 khối. Tầng 3: nhân vật to, đứng giữa nửa của mình.
# Chữ không đè nhân vật, 2 bên cân nhau, dải tối nhẹ trên cùng để chữ nổi mà nền vẫn sáng.
def fit(d,s,fontname,maxw,start):
    size=start
    while size>40:
        f=F(fontname,size); bb=d.textbbox((0,0),s,font=f,stroke_width=12)
        if bb[2]-bb[0]<=maxw: return size
        size-=4
    return size
def A():
    L=bg('assets/kit/sets_wide/set_trump_empty_casino.jpg',0.62); Rr=bg('assets/kit/sets_wide/set_trump_white_house.jpg',0.92)
    base=Image.new('RGBA',(W,H)); mask=Image.new('L',(W,H),0); md=ImageDraw.Draw(mask); md.rectangle([0,0,W//2,H],fill=255)
    base.paste(Rr,(0,0)); base.paste(L,(0,0),mask)
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for y in range(470):
        od.line([(0,y),(W,y)],fill=(8,10,20,int(170*(1-y/470)**1.4)))
    for y in range(H-160,H):
        od.line([(0,y),(W,y)],fill=(8,10,20,int(150*((y-(H-160))/160))))
    base=Image.alpha_composite(base,ov)
    d=ImageDraw.Draw(base); d.line([(W//2,0),(W//2,H)],fill=WHITE,width=6)
    lp=prop('pudgy_v_trump_stressed',560); rp=prop('pudgy_v_trump_king',600)
    paste(base,lp,W//4-lp.width//2,H-lp.height-30)
    paste(base,rp,3*W//4-rp.width//2,H-rp.height-30)
    d=ImageDraw.Draw(base)
    text(d,(W//2,92),'TRUMP GIÀU CỠ NÀO?',F('BeVietnamPro-ExtraBold.ttf',96),WHITE,stroke=10)
    big=min(fit(d,'PHÁ SẢN 4 LẦN','Anton-Regular.ttf',820,190),fit(d,'TỶ PHÚ','Anton-Regular.ttf',820,190))
    text(d,(W//4,305),'PHÁ SẢN 4 LẦN',F('Anton-Regular.ttf',big),(255,72,72),stroke=12)
    text(d,(3*W//4,305),'TỶ PHÚ',F('Anton-Regular.ttf',big),YEL,stroke=12)
    vsdot(base,W//2,680)
    d.text((W//2,1048),'SMART PENGUIN INSIGHTS',font=F('BeVietnamPro-ExtraBold.ttf',30),fill=(235,235,240),anchor='mm',stroke_width=3,stroke_fill=INK)
    return base
# Mẫu B: bí mật cái tên
def B():
    base=bg('assets/kit/sets_wide/set_trump_fifth_avenue.jpg',0.7,blur=2)
    d=ImageDraw.Draw(base)
    pill(base,960,135,'TRUMP GIÀU CỠ NÀO?',F('BeVietnamPro-ExtraBold.ttf',96))
    paste(base,prop('prop_trump_name_sign',300),120,330)
    paste(base,prop('pudgy_v_trump_tycoon',760),1110,320)
    d=ImageDraw.Draw(base)
    text(d,(560,760),'7 TỶ ĐÔ',F('Anton-Regular.ttf',300),YEL,stroke=16)
    text(d,(560,945),'CHỈ NHỜ MỘT CÁI TÊN?',F('BeVietnamPro-ExtraBold.ttf',70),WHITE,stroke=8)
    brand(base); return base
# Mẫu C: 4 lần phá sản
def C():
    base=bg('assets/kit/sets_wide/set_trump_atlantic_city.jpg',0.6,blur=1)
    d=ImageDraw.Draw(base)
    paste(base,prop('prop_trump_casino_chips',360),90,640)
    paste(base,prop('pudgy_v_trump_celebrate',720),1130,340)
    d=ImageDraw.Draw(base)
    text(d,(620,330),'PHÁ SẢN',F('BeVietnamPro-ExtraBold.ttf',150),WHITE,stroke=14)
    pill(base,960,110,'TRUMP GIÀU CỠ NÀO?',F('BeVietnamPro-ExtraBold.ttf',84))
    text(d,(620,560),'4 LẦN',F('Anton-Regular.ttf',300),RED,stroke=16,sfill=WHITE)
    pill(base,820,880,'VẪN THÀNH TỶ PHÚ',F('BeVietnamPro-ExtraBold.ttf',84),fill=(22,140,70))
    brand(base); return base
for k,f in (('A',A),('B',B),('C',C)):
    im=f().convert('RGB'); im.save(f'/home/user/thumbsrc/trump-thumb-{k}.jpg',quality=92,subsampling=0)
print('ok')
