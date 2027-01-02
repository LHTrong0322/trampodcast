# 10 bìa video dài "50 nguyên tắc tiền bạc" (02/01/2027, Trọng: "mẫu 1 tạm ổn nhưng câu từ chưa oke, làm thêm 10 cái thum gợi
# tò mò đa dạng"). Giữ bố cục mẫu 1: dòng trắng trên, con số to giữa, dòng trắng dưới, nhân vật bên phải nhìn người xem.
# Luật: chữ nằm ngang, không đè nhân vật, không lặp chữ tiêu đề ("50 nguyên tắc", "giàu"), số có trong video, không handle.
import sys
exec(open('/home/claude/trampodcast/scripts/posts/thumbs/drafts/trump-thumbs-make.py').read().split('# Mẫu A')[0])
GREEN=(46,204,113); PINK=(255,72,72)
def img(path,h):
    im=Image.open(R+path).convert('RGBA'); im=im.crop(im.getbbox()); r=h/im.height
    return im.resize((int(im.width*r),h),Image.LANCZOS)
def fit(d,s,fontname,maxw,start,stroke=12):
    size=start
    while size>40:
        bb=d.textbbox((0,0),s,font=F(fontname,size),stroke_width=stroke)
        if bb[2]-bb[0]<=maxw: return size
        size-=4
    return size
def shade(base,left=1200):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for x in range(left): od.line([(x,0),(x,H)],fill=(8,10,20,int(205*(1-x/left)**1.1)))
    for y in range(H-150,H): od.line([(0,y),(W,y)],fill=(8,10,20,int(140*((y-(H-150))/150))))
    return Image.alpha_composite(base,ov)
def make(setp,char,top,num,bot,numcol=YEL,dark=0.6,ch=860):
    base=shade(bg('assets/kit/sets_wide/'+setp+'.jpg',dark,blur=3))
    if 'mascot' in char: ch=760
    c=img(char,ch); x0=W-c.width-60; base.alpha_composite(c,(x0,H-c.height-10))
    # chữ nằm trọn bên trái nhân vật, chừa 50 px, không đè nhân vật
    mw=min(980,x0-50-40); cx=40+mw//2
    d=ImageDraw.Draw(base)
    text(d,(cx,200),top,F('BeVietnamPro-ExtraBold.ttf',fit(d,top,'BeVietnamPro-ExtraBold.ttf',mw,100,10)),WHITE,stroke=10)
    text(d,(cx,500),num,F('Anton-Regular.ttf',fit(d,num,'Anton-Regular.ttf',mw-40,380,16)),numcol,stroke=16)
    text(d,(cx,790),bot,F('BeVietnamPro-ExtraBold.ttf',fit(d,bot,'BeVietnamPro-ExtraBold.ttf',mw,96,10)),WHITE,stroke=10)
    brand(base); return base.convert('RGB')
T='assets/kit/props/pudgy_50nt_thao_'; M='assets/mascot/'
L=[ # (phông, nhân vật, dòng trên, số, dòng dưới, màu số)
 ('set_50nt_hcm_office_desk', M+'point.png', 'BẤM VÀO ĐÂY LÀ', '80%', 'BẠN ĐÃ ĐI RỒI', YEL),
 ('set_50nt_rented_room_night', T+'phone_worried_pink.png', 'LƯƠNG 12 TRIỆU', 'NGÀY 25', 'TÀI KHOẢN HẾT SẠCH', PINK),
 ('set_50nt_hcm_office_desk', T+'milktea_pink.png', 'LY TRÀ SỮA 45K', '16 TRIỆU', 'BAY MẤT MỖI NĂM', PINK),
 ('set_50nt_stock_screen_red', M+'shock.png', 'CHỈ VÌ TRỄ 15 NĂM', '-11 TỶ', 'LÚC 60 TUỔI', PINK),
 ('set_50nt_phone_shop', M+'calculator.png', 'SĂN MÃ GIẢM 50K', 'LỖ 550K', 'MÀ KHÔNG HAY BIẾT', PINK),
 ('set_50nt_rented_room_night', T+'phone_worried_pink.png', 'LƯỚT ĐIỆN THOẠI', '1.400 GIỜ', 'MẤT TRẮNG MỖI NĂM', YEL),
 ('set_50nt_hcm_office_desk', T+'saving_happy_pink.png', 'LƯƠNG 20 TRIỆU', '11 TRIỆU', 'TỰ CHẢY VÀO ĐẦU TƯ', GREEN),
 ('set_50nt_hospital_corridor', T+'hospital_call_pink.png', 'MẸ NẰM VIỆN', '6 CUỘC GỌI', 'ĐỂ VAY 20 TRIỆU', YEL),
 ('set_50nt_living_room', M+'idea.png', 'NGUYÊN TẮC SỐ', '11 & 38', 'CÓ THỂ ĐỔI ĐỜI BẠN', YEL),
 ('set_50nt_boutique_mall', T+'writing_note_pink.png', 'MÓN NÀO TRÊN 2 TRIỆU', 'ĐỢI 72 GIỜ', 'RỒI HẴNG MUA', GREEN),
]
out=sys.argv[1] if len(sys.argv)>1 else '/home/user/work/thumb'
for i,a in enumerate(L,1): make(*a).save(f'{out}/50nt-bia-{i:02d}.jpg',quality=92)
