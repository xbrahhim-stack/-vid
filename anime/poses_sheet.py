import paths as PA
import skia, math, sys
import anime_body as B
W,H=3200,1500
surf=skia.Surface(W,H); c=surf.getCanvas(); c.clear(skia.Color(236,232,226))
s=.32; gy=1380
# run cycle 4 phases
for i in range(4): B.draw_side(c,"minato",i*.1,150+i*300,gy-760,.3,run=i/4, emotion="angry" if i%2 else "shout")
for i in range(2): B.draw_side(c,"akari",.3,150+i*300,gy,.3,run=.12+i*.5, emotion="worried")
# sitting side + front
B.draw_side(c,"shizue",0,900,gy,s,sit=True,chair=True,emotion="soft",talk=.4)
B.draw_full(c,"minato",0,1300,gy,s,sit=True,chair=True,emotion="tired")
# hold hands
xa,xb=1650,1850
B.draw_full(c,"minato",0,xa,gy,s,reach={"R":((xa+xb)/2, gy-330*1)}) if False else None
mid=((xa+xb)/2, gy-0.32*1000)
la=((mid[0]-xa)/s,(mid[1]-gy)/s); lb=((mid[0]-xb)/s,(mid[1]-gy)/s)
B.draw_full(c,"minato",0,xa,gy,s,reach={"R":la},look=(6,0))
B.draw_full(c,"akari",0,xb,gy,s,reach={"L":lb},emotion="smile",look=(-6,0))
# hand on shoulder: soma on minato
xm,xs=2200,2400
sx,sy=B.shoulder_at(xm,gy,s,1)
B.draw_full(c,"soma",0,xs,gy,s,arms=("R",),turn=-.5,emotion="sad")
B.draw_full(c,"minato",0,xm,gy,s,emotion="tired",turn=.3)
B.draw_full(c,"soma",0,xs,gy,s,arms=("L",),body=False,turn=-.5,reach={"L":((sx-xs)/s,(sy-gy)/s,True)})
# hug (side): shizue <-> minato
hx=2800; d=95; s_=s
B.draw_side(c,"minato",0,hx+d,gy,s,facing=-1,parts=("far","body"),far_arm=("ik",d/s+10,-1350),emotion="sad",lean=6)
B.draw_side(c,"shizue",0,hx,gy,s*.9,parts=("far","body"),far_arm=("ik",d/s/.9+30,-1450),emotion="cry",lean=8)
B.draw_side(c,"minato",0,hx+d,gy,s,facing=-1,parts=("near",),near_arm=("ik",d/s+40,-1300),lean=6)
B.draw_side(c,"shizue",0,hx,gy,s*.9,parts=("near",),near_arm=("ik",d/s/.9+50,-1350),lean=8)
# 3/4 turns
for i,tv in enumerate((-1,-.5,0,.5,1)):
    B.draw_full(c,"akari",0,1700+i*170,gy-820,.22,turn=tv,emotion="soft")
    B.draw_full(c,"hayate",0,2600+i*120,gy-820,.17,turn=tv,emotion="neutral") if i<5 else None
surf.makeImageSnapshot().save(sys.argv[1] if len(sys.argv) > 1 else PA.out('poses.png'))
