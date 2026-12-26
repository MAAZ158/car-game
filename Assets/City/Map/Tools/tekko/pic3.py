import cairocffi as c,cv2,sys
A=[('/tmp/u0.png',743,0,'Tekko Yard, bigger: the new map'),('/tmp/u1.png',740,110,'The whole district'),('/tmp/u2.png',640,110,'The scrapyard now has its own big block'),('/tmp/u3.png',640,120,'Drift pad, diner and lorries')]
W=1400;s=c.ImageSurface(c.FORMAT_RGB24,W,sum(a[1] for a in A)+30);g=c.Context(s);y=0;g.select_font_face('DejaVu Sans',0,1)
for f,h,o,t in A:
    g.save();g.rectangle(0,y,W,h);g.clip();g.set_source_surface(c.ImageSurface.create_from_png(f),0,y-o);g.paint();g.restore()
    g.set_font_size(24);e=g.text_extents(t);g.set_source_rgba(.05,.06,.1,.88);g.rectangle(15,y+16,e[2]+18,36);g.fill();g.set_source_rgb(1,1,1);g.move_to(24,y+42);g.show_text(t);y+=h+10
s.write_to_png('/tmp/l.png');cv2.imwrite(sys.argv[1],cv2.imread('/tmp/l.png'),[1,87])
