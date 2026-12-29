from kit import *
def build():
    b=B('demo')
    ops=[arch(-1,1,.5,3),rect(2.2,3.4,1,3.2),rect(-3.4,-2.2,1,3.2)]
    wall(b,-5,5,0,6,'redbrick',ops);[window(b,o,.18,'frame_dark',4,6) for o in ops];b.box(-5,5,.3,5,0,6,'redbrick','s')
    b.sweep([(-5,0),(5,0),(5,5),(-5,5)],[(0,0),(.1,.05),(.1,.2),(.45,.35),(.5,.5),(0,.55)],'marble',True,6);b.at(z=0)
    hip(b,-5,5,0,5,6.6,1.8,'tile_orange',.5);b.pop();b.lathe([(.5,0),(.5,.1),(.42,.2),(.36,3.2),(.45,3.4)],'marble',96,-6,-1,flute=(24,.06))
    with b.at(7,0,0,30): b.box(-1,1,-1,1,0,2,'greybrick');b.ball(.5,0,0,2.5,'copper')
    b.build()
