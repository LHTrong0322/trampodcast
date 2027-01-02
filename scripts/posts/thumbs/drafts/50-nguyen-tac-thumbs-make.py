# Bìa video dài "50 nguyên tắc về tiền bạc" (02/01/2027). Tiêu đề giữ đúng bản dịch, bìa tạo tò mò bằng con số và nghịch lý.
# Luật: chữ nằm ngang, không đè nhân vật, nhân vật vừa khung, không handle, không gạch dài, không nguồn.
import sys
exec(open('/home/claude/trampodcast/scripts/posts/thumbs/drafts/trump-thumbs-make.py').read().split('# Mẫu A')[0])
GREEN=(46,204,113)
def fit(d,s,fontname,maxw,start,stroke=12):
    size=start
    while size>40:
        f=F(fontname,size); bb=d.textbbox((0,0),s,font=f,stroke_width=stroke)
        if bb[2]-bb[0]<=maxw: return size
        size-=4
    return size
def shade(base,left=0):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    if left:
        for x in range(left): od.line([(x,0),(x,H)],fill=(8,10,20,int(200*(1-x/left)**1.1)))
    for y in range(H-150,H): od.line([(0,y),(W,y)],fill=(8,10,20,int(140*((y-(H-150))/150))))
    return Image.alpha_composite(base,ov)
def big(d,cx,cy,s,font,fill,maxw,start,stroke=14):
    text(d,(cx,cy),s,F(font,fit(d,s,font,maxw,start,stroke)),fill,stroke=stroke)
def A():
    """1 quyết định = 80%: Thảo vui ôm heo đất, phòng làm việc."""
    base=shade(bg('assets/kit/sets_wide/set_50nt_hcm_office_desk.jpg',0.62,blur=3),left=1200)
    th=prop('pudgy_50nt_thao_saving_happy_pink',860); paste(base,th,W-th.width-70,H-th.height-10)
    d=ImageDraw.Draw(base)
    big(d,560,200,'CHỈ 1 QUYẾT ĐỊNH','BeVietnamPro-ExtraBold.ttf',WHITE,960,100,10)
    big(d,560,500,'80%','Anton-Regular.ttf',YEL,900,400,16)
    big(d,560,780,'ĐƯỜNG LÀM GIÀU','BeVietnamPro-ExtraBold.ttf',WHITE,960,92,10)
    brand(base); return base.convert('RGB')
def B():
    """Lương 12 triệu, ngày 25 về 0: Thảo lo lắng nhìn điện thoại."""
    base=shade(bg('assets/kit/sets_wide/set_50nt_rented_room_night.jpg',0.55,blur=3),left=1200)
    th=prop('pudgy_50nt_thao_phone_worried_pink',860); paste(base,th,W-th.width-80,H-th.height-10)
    d=ImageDraw.Draw(base)
    big(d,560,220,'LƯƠNG 12 TRIỆU','BeVietnamPro-ExtraBold.ttf',WHITE,960,110,10)
    big(d,560,470,'NGÀY 25','Anton-Regular.ttf',YEL,940,240,14)
    big(d,560,730,'VỀ 0 ĐỒNG','Anton-Regular.ttf',(255,72,72),940,230,14)
    brand(base); return base.convert('RGB')
def C():
    """Nghịch lý: 50 triệu vẫn nghèo, 10 triệu lại dư: 2 dòng so sánh, Thảo uống trà sữa."""
    base=shade(bg('assets/kit/sets_wide/set_50nt_boutique_mall.jpg',0.5,blur=4),left=1250)
    th=prop('pudgy_50nt_thao_milktea_pink',840); paste(base,th,W-th.width-80,H-th.height-10)
    d=ImageDraw.Draw(base)
    big(d,580,220,'50 TRIỆU','Anton-Regular.ttf',(255,72,72),900,250,14)
    big(d,580,395,'VẪN NGHÈO','BeVietnamPro-ExtraBold.ttf',WHITE,900,110,10)
    big(d,580,665,'10 TRIỆU','Anton-Regular.ttf',GREEN,900,250,14)
    big(d,580,845,'VẪN DƯ','BeVietnamPro-ExtraBold.ttf',WHITE,900,110,10)
    brand(base); return base.convert('RGB')
out=sys.argv[1] if len(sys.argv)>1 else '/home/user/work/thumb'
for n,f in (('A',A),('B',B),('C',C)): f().save(f'{out}/50-nguyen-tac-thumb-{n}.jpg',quality=92)
