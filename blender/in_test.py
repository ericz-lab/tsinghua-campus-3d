from inkit import *
PLAIN['t_wall']=((.7,.68,.62),.8,0);PLAIN['t_red']=((.4,.05,.04),.6,0);PLAIN['t_floor']=((.35,.3,.25),.25,0)
EMIT['t_lamp']=((1,.9,.75),8.)
def chair():
    b=B('chair');b.box(-.22,.22,-.22,.22,.42,.46,'t_red');b.box(-.22,.22,.18,.22,.46,.9,'t_red')
    for x in(-.2,.17):
        for y in(-.2,.17):b.box(x,x+.03,y,y+.03,0,.42,'steel')
    return b.build()
ITEMS={'chair':chair}
def build():
    R=Room('test','测试',spawn=(0,1,0,0));b=B('s');b.box(-6,6,0,16,-.1,0,'t_floor','b');b.box(-6,6,0,16,5,5.1,'t_wall','t')
    ops=[rect(-1.4+k*4-4,1.4+k*4-4,1,3.6) for k in range(3)]
    b.fill([(-6,0,0),(-6,0,5),(6,0,5),(6,0,0)][::-1],'t_wall');b.fill([(-6,16,0),(6,16,0),(6,16,5),(-6,16,5)],'t_wall')
    b.box(-6.1,-6,0,16,0,5,'t_wall');b.box(6,6.1,0,16,0,5,'t_wall')
    for k in range(3):b.face([(5.99,3+k*4,1),(5.99,5.5+k*4,1),(5.99,5.5+k*4,4),(5.99,3+k*4,4)][::-1],'in_sky');R.window([(5.98,5.5+k*4,1),(5.98,3+k*4,1),(5.98,3+k*4,4),(5.98,5.5+k*4,4)][::-1])
    for i in range(6):b.box(-6,6,10+i*.9,16,i*.16,(i+1)*.16,'t_floor','b')
    for x in(-3,0,3):b.box(x-.6,x+.6,4,4.3,4.9,4.98,'t_lamp');R.lamp((x,4.15,4.85),80,(1.2,.3),4000,'area')
    R.add(b)
    for i in range(6):
        for j in range(5):R.put('chair',-2.5+j*1.1,4+i*.9,0,180)
    R.exit(-1,1,0,.6);R.view('a',(-4.5,.8,1.7),(1,10,1.2),62);return R
