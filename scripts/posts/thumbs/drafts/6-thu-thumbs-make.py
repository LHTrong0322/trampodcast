# Bìa video dài "Âm thầm mua 6 thứ" (29/12). Tiêu đề dài giữ đúng bản dịch, nên bìa tạo tò mò bằng con số và nghịch lý.
# Luật: chữ không đè nhân vật, nhân vật vừa khung, không handle @Trong0322, không gạch dài, không nguồn.
import sys
sys.path.insert(0, '/home/claude/trampodcast/scripts/posts/thumbs/drafts')
exec(open('/home/claude/trampodcast/scripts/posts/thumbs/drafts/trump-thumbs-make.py').read().split('# Mẫu A')[0])
def fit(d,s,fontname,maxw,start):
    size=start
    while size>40:
        f=F(fontname,size); bb=d.textbbox((0,0),s,font=f,stroke_width=12)
        if bb[2]-bb[0]<=maxw: return size
        size-=4
    return size
def shade(base,top=0,left=0):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    if left:
        for x in range(left): od.line([(x,0),(x,H)],fill=(8,10,20,int(190*(1-x/left)**1.2)))
    for y in range(H-150,H): od.line([(0,y),(W,y)],fill=(8,10,20,int(140*((y-(H-150))/150))))
    return Image.alpha_composite(base,ov)
def A():
    """800 TRIỆU vì 1 câu nói: ông Tư trẻ bên chiếc Dream, bố vợ nhỏ phía sau."""
    base=shade(bg('assets/kit/sets_wide/set_tu_courtyard_dream.jpg',0.78),left=1250)
    tu=prop('ong_tu_young_dream_moss',640); paste(base,tu,1180,H-tu.height-40)
    d=ImageDraw.Draw(base)
    text(d,(560,170),'1 CÂU NÓI CỦA BỐ VỢ',F('BeVietnamPro-ExtraBold.ttf',fit(d,'1 CÂU NÓI CỦA BỐ VỢ','BeVietnamPro-ExtraBold.ttf',960,92)),WHITE,stroke=10)
    s=fit(d,'800 TRIỆU','Anton-Regular.ttf',980,260)
    text(d,(560,420),'800 TRIỆU',F('Anton-Regular.ttf',s),(255,72,72),stroke=14)
    text(d,(560,660),'VÌ MỘT CHIẾC XE',F('BeVietnamPro-ExtraBold.ttf',80),YEL,stroke=10)
    brand(base); return base.convert('RGB')
def B():
    """6 thứ mua trong im lặng: 6 thẻ úp, ông Tư đứng phải."""
    base=shade(bg('assets/kit/sets_wide/set_tu_appraisal_office.jpg',0.55,blur=6))
    d=ImageDraw.Draw(base)
    text(d,(690,140),'MUA TRONG IM LẶNG',F('BeVietnamPro-ExtraBold.ttf',96),WHITE,stroke=10)
    cw,ch,g=158,214,22; x0=690-(6*cw+5*g)//2; y0=300
    for i in range(6):
        x=x0+i*(cw+g); d.rounded_rectangle([x-6,y0-6,x+cw+6,y0+ch+6],radius=22,fill=YEL)
        d.rounded_rectangle([x,y0,x+cw,y0+ch],radius=18,fill=INK)
        text(d,(x+cw//2,y0+ch//2),'?',F('Anton-Regular.ttf',150),YEL,stroke=0)
    text(d,(690,690),'10 NĂM SAU TỰ DO',F('Anton-Regular.ttf',140),YEL,stroke=12)
    tu=prop('ong_tu_appraiser_moss',700); paste(base,tu,W-tu.width-40,H-tu.height-30)
    brand(base); return base.convert('RGB')
out=sys.argv[1] if len(sys.argv)>1 else '/home/user/work/thumb'
A().save(out+'/6-thu-thumb-A.jpg',quality=92); B().save(out+'/6-thu-thumb-B.jpg',quality=92)
