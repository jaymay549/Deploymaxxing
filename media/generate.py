"""Generate the original README illustrations. Requires Pillow and the fonts listed below."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
p=Path(__file__).parent
F=Path('/usr/share/fonts/truetype/artifacts')
bg='#0a0c10'; ink='#f4f1e9'; mint='#baff68'; muted='#9da8b2'; line='#27313a'; green='#78d89b'
def font(f,size):
    return ImageFont.truetype(str(F/f),size)
def head(s): return font('space-grotesk/SpaceGrotesk_700Bold.ttf',s)
def body(s): return font('inter/Inter_400Regular.ttf',s)
def mono(s): return font('dm-mono/DMMono_400Regular.ttf',s)
def txt(d,xy,s,size=24,color=ink,face=mono,anchor=None):
    d.text(xy,s,font=face(size),fill=color,anchor=anchor)
def base(w,h):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    for x in range(0,w,40): d.line((x,0,x,h),fill='#10171b')
    for y in range(0,h,40): d.line((0,y,w,y),fill='#10171b')
    return im,d
def box(d,xy,fill='#151b20',outline=line,r=22):
    d.rounded_rectangle(xy,r,fill,outline,width=2)
def pill(d,xy,s,color=mint):
    x,y=xy; bb=d.textbbox((0,0),s,font=mono(20)); w=bb[2]+30
    d.rounded_rectangle((x,y,x+w,y+40),20,fill=color)
    txt(d,(x+15,y+7),s,20,bg)
def triangle(d,x,y,size,color):
    d.polygon([(x,y+size),(x+size//2,y),(x+size,y+size)],fill=color)

im,d=base(1440,720)
txt(d,(60,48),'D E P L O Y M A X X I N G   /   0 0 1',21,mint)
txt(d,(60,115),'DEPLOY',138,ink,head)
txt(d,(60,230),'MAXXING.',138,mint,head)
txt(d,(66,407),'Every real change deserves its own preview.',30,ink,body)
txt(d,(66,459),'A very serious tool for a very silly metric.',24,muted,body)
pill(d,(66,538),'PREVIEW ONLY')
txt(d,(67,624),'THE ART OF SHIPPING SMALL.',22,muted)
box(d,(855,100,1380,600),'#111719','#3e5444')
txt(d,(892,135),'LOCAL RECEIPTS',23,muted)
txt(d,(890,181),'042',142,mint,head)
txt(d,(899,349),'+1  tiny button fix',25,ink)
pts=[(897,538),(944,524),(975,510),(1019,512),(1050,476),(1092,478),(1145,450),(1190,451),(1231,407),(1281,407),(1341,365)]
for y in range(410,560,37): d.line((895,y,1342,y),fill='#263b2c')
d.line(pts,fill=mint,width=6,joint='curve')
for x,y in pts: d.ellipse((x-5,y-5,x+5,y+5),fill=mint)
txt(d,(1360,617),'ILLUSTRATIVE • NOT VERCEL DATA',16,muted,mono,'ra')
im.save(p/'hero.png',optimize=True)

# Illustrated terminal simulation with animation + a living counter.
lines=[
('you › fix the typo in the button',ink),
('agent ✓ changed “Submt” to “Submit”',ink),
('agent ✓ tests passed',green),
('$ deploymaxx.py plan',muted),
('READY: one new source snapshot, one preview.',mint),
('$ deploymaxx.py ship --apply --message "fix typo"',muted),
('··· creating a preview',muted),
('✓ REAL CHANGE SHIPPED',mint),
('Preview: https://example-preview.vercel.app',ink),
('The typo is gone. The number is up.',mint),
]
frames=[]
for t in range(72):
    im,d=base(1080,600)
    box(d,(28,25,1052,574),'#10151a','#35404a',18)
    for j,c in enumerate(['#ff716b','#edc16d','#79da87']): d.ellipse((54+j*24,47,66+j*24,59),fill=c)
    txt(d,(540,43),'deploymaxxing session  /  simulated demo',18,muted,mono,'ma')
    d.line((28,78,1052,78),fill=line,width=2)
    shown=min(len(lines), max(0,(t-3)//5+1))
    for i,(s,c) in enumerate(lines[:shown]):
        txt(d,(54,102+i*35),s,21,c)
    if shown<len(lines):
        txt(d,(54,102+shown*35),'▌' if t%8<4 else ' ',21,mint)
    box(d,(54,472,1025,548),'#1d2c1f','#39523c',13)
    txt(d,(75,488),'SUCCESSFUL LOCAL RECEIPTS',18,muted)
    txt(d,(1005,482),str(42 if shown>=8 else 41).zfill(3),43,mint,head,'ra')
    if shown>=8: txt(d,(75,517),'+1  actual change, actual preview',19,mint)
    else: txt(d,(75,517),'waiting for a real change…',19,ink)
    frames.append(im)
frames[0].save(p/'demo.gif',save_all=True,append_images=frames[1:],duration=[100]*64+[220]*8,loop=0,optimize=True,disposal=1)

# Reaction meme, deliberately original art.
im,d=base(1200,630)
txt(d,(45,34),'THE DEPLOYMAXXING MINDSET',23,mint)
box(d,(45,83,582,574),'#14191e','#414c55')
box(d,(618,83,1155,574),'#152318','#4c6c4c')
txt(d,(75,111),'NORMAL DEV',26,muted)
txt(d,(648,111),'DEPLOYMAXXER',26,mint)
txt(d,(75,177),'“I fixed',48,ink,head)
txt(d,(75,235),'a typo.”',48,ink,head)
txt(d,(648,177),'“I shipped',48,ink,head)
txt(d,(648,235),'a release.”',48,ink,head)
d.rounded_rectangle((75,350,550,440),15,fill='#212a30')
txt(d,(100,371),'- Submt',26,'#ee9090')
txt(d,(100,404),'+ Submit',26,green)
d.rounded_rectangle((648,350,1125,440),15,fill='#243c23')
txt(d,(670,367),'PREVIEW CREATED',21,mint)
txt(d,(1100,358),'+1',53,mint,head,'ra')
txt(d,(75,485),'one character',23,muted,body)
txt(d,(648,485),'one character. one preview.',23,mint,body)
txt(d,(1150,597),'SATIRE / REAL CHANGES ONLY',19,muted,mono,'ra')
im.save(p/'meme.png',optimize=True)

frames=[]
for t in range(36):
    im,d=base(960,420)
    txt(d,(35,30),'DEPLOYMAXXING / LOCAL RECEIPT STREAK',20,mint)
    box(d,(35,84,925,378),'#121b16','#3e5840')
    n=min(5,int(t/5))
    txt(d,(65,123),'0'+str(37+n),134,mint,head)
    txt(d,(65,281),['Typos are real work.','Button aligned.','Alt text added.','Dead link fixed.','Empty state improved.','Five fixes. Five previews.'][n],26,ink,body)
    for i in range(5):
        x=590+i*53
        d.rounded_rectangle((x,208-i*21,x+39,310),8,fill=(mint if i<n else '#25332a'))
    txt(d,(890,339),'SIMULATED',16,muted,mono,'ra')
    frames.append(im)
frames[0].save(p/'number-go-up.gif',save_all=True,append_images=frames[1:],duration=[100]*30+[220]*6,loop=0,optimize=True,disposal=1)
