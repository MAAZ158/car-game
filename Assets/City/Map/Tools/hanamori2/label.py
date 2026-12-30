import numpy as np
from PIL import Image,ImageDraw,ImageFont
a=Image.open('raw.png').convert('RGB');k=1.5;a=a.crop((0,int(230*k),a.width,int(2120*k)));s=.62;a=a.resize((int(a.width*s),int(a.height*s)),3);P=460;im=Image.new('RGB',(a.width+P,a.height),(246,243,238));im.paste(a,(P,0));d=ImageDraw.Draw(im)
f=lambda n,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),n)
Q=lambda x,z:(P+(x-3700)*k*s,(z+2680-230)*k*s)
d.text((34,40),'Hanamori II',font=f(44),fill=(60,48,56));d.text((36,98),'Sakura hillside, north is up',font=f(20,0),fill=(110,96,104))
L=[((4390,-2050),'Hairpin road','Five hairpin bends down\nthe slope, 44 wide'),((4170,-2112),'Lookout','Meeting place with a very\nold cherry tree'),((4300,-1945),'Stepped stream','Four ponds, small falls,\nruns under the road'),((4212,-1660),'Stone stairs','Straight down on foot,\nwith lanterns'),((4235,-1306),'Dealership','Stays where it is'),((4185,-870),'Picnic glade','With a foot trail'),((4442,-1625),'East Highway','Looks like it does now')]
y=170
for i,(q,t,u) in enumerate(L,1):
    c=(196,74,112);x0,y0=Q(*q)
    for x,z in((x0,y0),(54,y+22)): d.ellipse((x-19,z-19,x+19,z+19),fill=c,outline='white',width=3);d.text((x,z),str(i),font=f(21),fill='white',anchor='mm')
    d.text((90,y),t,font=f(25),fill=(60,48,56));d.text((90,y+34),u,font=f(19,0),fill=(100,88,96),spacing=5);y+=118
y+=20;d.text((36,y),'Blossom colour',font=f(25),fill=(60,48,56));y+=44
for c,t in(((250,238,242),'Top: nearly white'),((246,206,216),'Middle: pale pink'),((242,188,204),'Bottom: deeper pink'),((52,92,60),'Dark: cedars and pines')): d.ellipse((38,y,68,y+30),fill=c,outline=(150,130,140));d.text((90,y+3),t,font=f(20,0),fill=(80,68,76));y+=46
im.save('Hanamori_2_plan.jpg',quality=88);print(im.size)
