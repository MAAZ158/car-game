import cairocffi as c,cv2,sys
Hs=[(1,780,40),(2,640,120),(3,560,130),(4,640,130)]
W=1400;s=c.ImageSurface(c.FORMAT_RGB24,W,sum(h for _,h,_ in Hs)+30);g=c.Context(s);y=0;T0=[]
for i,h,o in Hs:
    g.save();g.rectangle(0,y,W,h);g.clip();g.set_source_surface(c.ImageSurface.create_from_png(f'/tmp/t{i}.png'),0,y-o);g.paint();g.restore();T0.append(y);y+=h+10
g.select_font_face('DejaVu Sans',0,1)
def T(t,x,y,z=19):
    g.set_font_size(z);e=g.text_extents(t);g.set_source_rgba(.05,.06,.1,.88);g.rectangle(x-9,y-z,e[2]+18,z*1.5);g.fill();g.set_source_rgb(1,1,1);g.move_to(x,y);g.show_text(t)
for t,y in zip(('Tekko Yard: the night factory','The main street, pipes overhead','Drive through the steelworks, past the glowing metal','The scrapyard'),T0): T(t,24,y+42,25)
for l in eval(open('labels.txt').read()): T(*l)
s.write_to_png('/tmp/l.png');cv2.imwrite(sys.argv[1],cv2.imread('/tmp/l.png'),[1,89])
