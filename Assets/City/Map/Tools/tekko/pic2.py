import cairocffi as c,cv2,sys
Hs=[(1,800,0),(2,680,60),(3,600,60),(4,620,110),(5,680,40),(6,560,160)]
N=('Tekko Yard: the night factory','The main street','Inside the steelworks: you drive right through','The scrapyard and workshop','The refinery','The drift pad and diner')
W=1400;s=c.ImageSurface(c.FORMAT_RGB24,W,sum(h for _,h,_ in Hs)+50);g=c.Context(s);y=0;g.select_font_face('DejaVu Sans',0,1)
def T(t,x,y,z=19):
    g.set_font_size(z);e=g.text_extents(t);g.set_source_rgba(.05,.06,.1,.88);g.rectangle(x-9,y-z,e[2]+18,z*1.5);g.fill();g.set_source_rgb(1,1,1);g.move_to(x,y);g.show_text(t)
for (i,h,o),t in zip(Hs,N):
    g.save();g.rectangle(0,y,W,h);g.clip();g.set_source_surface(c.ImageSurface.create_from_png(f'/tmp/t{i}.png'),0,y-o);g.paint();g.restore();T(t,24,y+42,25);y+=h+10
s.write_to_png('/tmp/l.png');cv2.imwrite(sys.argv[1],cv2.imread('/tmp/l.png'),[1,86])
