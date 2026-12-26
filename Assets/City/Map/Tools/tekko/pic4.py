import cairocffi as c,cv2,sys
A=[('/tmp/top.png',816,0,1400/1500,'Tekko Yard: the whole corner, seen from above'),('/tmp/v1.png',720,130,1,'The same in 3D'),('/tmp/v2.png',620,130,1,'Coming in on the coast highway'),('/tmp/v3.png',620,130,1,'The main street')]
W=1400;s=c.ImageSurface(c.FORMAT_RGB24,W,sum(a[1] for a in A)+30);g=c.Context(s);y=0;g.select_font_face('DejaVu Sans',0,1)
for f,h,o,k,t in A:
    g.save();g.rectangle(0,y,W,h);g.clip();g.translate(0,y-o);g.scale(k,k);g.set_source_surface(c.ImageSurface.create_from_png(f),0,0);g.paint();g.restore()
    g.set_font_size(24);e=g.text_extents(t);g.set_source_rgba(.05,.06,.1,.88);g.rectangle(15,y+14,e[2]+18,36);g.fill();g.set_source_rgb(1,1,1);g.move_to(24,y+40);g.show_text(t);y+=h+10
s.write_to_png('/tmp/l.png');cv2.imwrite(sys.argv[1],cv2.imread('/tmp/l.png'),[1,85])
