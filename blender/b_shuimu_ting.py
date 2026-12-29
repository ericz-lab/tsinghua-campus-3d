"""自清亭 (square, green posts, Suzhou-style painted beams, breast walls with carved grey brick) and 闻亭 (hexagonal, red, with the bell) at 水木清华.
ziqing(b,lv) / wen(b,lv): frame of the pavilion, z=0 = ground, front (way in) to -y. Placed by b_shuimu.extra(). Photos: ref/shuimu/tp_ziqingting.jpg, tp_ziqing_far.jpg, 清華大學自清亭.jpg, 自清亭.jpg, 清華大學聞亭.jpg, 聞亭古鐘.jpg. Painted parts: tex/sh_paint_* (b_shuimu_paint.py)."""
from zkit import *
import math,re
from b_shuimu_paint import CELL
PLAIN.update(tg_green=((.012,.085,.055),.35,0),tg_raft=((.016,.105,.075),.5,0),tg_red=((.155,.022,.017),.42,0),tg_beam=((.135,.020,.016),.5,0),tg_edge=((.30,.030,.020),.55,0),tg_tile=((.175,.178,.172),.8,0),tg_pan=((.085,.088,.085),.88,0),tg_ridge=((.255,.255,.24),.85,0),tg_dark=((.13,.132,.128),.85,0),
  tg_cope=((.30,.285,.24),.9,0),tg_lat=((.016,.075,.050),.45,0),tg_black=((.014,.015,.016),.3,0),tg_gold=((.62,.40,.09),.4,.3),tg_bell=((.060,.066,.045),.5,.4),tg_floor=((.19,.19,.185),.8,0),tg_stone=((.25,.25,.235),.85,0))
PT='sh_paint'
def cell(n,m=0):x0,y0,x1,y1=CELL[n];u0,u1,v0,v1=x0/1024,x1/1024,1-y1/1024,1-y0/1024;return (u1,u0,v0,v1) if m else (u0,u1,v0,v1)
def paint(b,q,n,m=0,u=(0,1),v=(0,1)):
    """quad q (lower left, lower right, upper right, upper left seen from outside) with a cell of the painted sheet"""
    u0,u1,v0,v1=cell(n,m);U=lambda t:u0+(u1-u0)*t;W=lambda t:v0+(v1-v0)*t;b.face(q,PT,[(U(u[0]),W(v[0])),(U(u[1]),W(v[0])),(U(u[1]),W(v[1])),(U(u[0]),W(v[1]))])
def roof(b,n,ap,R0,ze,H,lift,out,lv,zp,thick=.10,rafs=20,beast=True):
    """tiled tent roof: n sides, eave apothem ap, eave level ze at mid side, corners lifted and pushed out; zp = top of the beams at apothem R0. Closed underneath by boarding and two rows of rafters"""
    tn=math.tan(math.pi/n);NU={2:12,1:8,0:4,-1:1}[lv];NT={2:9,1:6,0:3,-1:2}[lv];a1=.16
    def pt(u,t,dz=0.):
        """u -1..1 along the side, t 0 eave .. 1 apex; the side k=0 faces -y"""
        a=ap+(a1-ap)*t;k=(1-t)**2.2;c=abs(u)**3.2;e=1+out*c*k;z=ze+H*(.46*t+.54*t**2.1)+lift*c*k;return (u*a*tn*e,-a*e,z+dz)
    T=[(i/NT) for i in range(NT+1)];U=[-1+2*i/NU for i in range(NU+1)]
    if lv>0:U=[math.copysign(abs(u)**.8,u) for u in U]
    x_=2*ap*tn;m=max(6,round(x_/(.215 if lv>1 else .30)));m+=m%2
    for k in range(n):
        with b.at(0,0,0,360*k/n):
            for i in range(NU):
                for j in range(NT):
                    b.face([pt(U[i],T[j]),pt(U[i+1],T[j]),pt(U[i+1],T[j+1]),pt(U[i],T[j+1])],'tg_pan' if lv>0 else 'tg_tile',None,True)
                    if lv>0:b.face([pt(U[i],T[j+1],-.045),pt(U[i+1],T[j+1],-.045),pt(U[i+1],T[j],-.045),pt(U[i],T[j],-.045)],'tg_beam')      # boarding under the tiles, seen from inside
                p,q=pt(U[i],0),pt(U[i+1],0);p1,q1=pt(U[i],0,-thick),pt(U[i+1],0,-thick);b.face([p1,q1,q,p],'tg_edge' if lv>=0 else 'tg_dark')
                # soffit: boarding from the eave to the beam line
                s=.955;f=lambda w,e:(w*R0*tn*e,-R0*e,zp);b.face([q1,p1,f(U[i],1),f(U[i+1],1)],'tg_beam')
            if lv<0:continue
            if lv>0:                                          # tube tiles with their round ends, drip tiles between
                w=.062;h=.055
                for i in range(m):
                    x=(i+.5-m/2)*x_*1.02/m;tm=min(1,max(0,(ap-abs(x)/tn/1.02)/(ap-a1)));
                    if tm<.04:continue
                    L=max(2,round((7 if lv>1 else 4)*tm)+1);P=[]
                    for j in range(L+1):t=tm*j/L;a=ap+(a1-ap)*t;P.append(pt(max(-1,min(1,x/(a*tn))),t))
                    sec=[(-w,.0),(-w*.62,h*.9),(w*.62,h*.9),(w,.0)] if lv>1 else [(-w*1.25,0),(0,h*1.1),(w*1.25,0)]
                    for p,q in zip(P,P[1:]):
                        for (s0,h0),(s1,h1) in zip(sec,sec[1:]):b.face([(p[0]+s0,p[1],p[2]+h0),(p[0]+s1,p[1],p[2]+h1),(q[0]+s1,q[1],q[2]+h1),(q[0]+s0,q[1],q[2]+h0)],'tg_tile',None,lv>1)
                    p=P[0];r=.066;K=9 if lv>1 else 6;C=[(p[0]+r*math.cos(2*math.pi*g/K),p[1]-.025,p[2]+.012+r*math.sin(2*math.pi*g/K)) for g in range(K)];b.face(C,'tg_ridge')
                    if lv>1:
                        C2=[(x0,p[1]+.02,z0) for x0,_,z0 in C]
                        for g in range(K):b.face([C[g],C2[g],C2[(g+1)%K],C[(g+1)%K]],'tg_tile')
                        for s0,v0 in((1,.045),(.72,.03)):
                            g=x_*1.02/m*.40*s0;c=p[0]+x_*1.02/m*.5
                            if c<x_/2:b.face([(c-g,p[1]-.018-(1-s0)*.02,p[2]+.0),(c-g*.8,p[1]-.018-(1-s0)*.02,p[2]-v0*.8),(c,p[1]-.018-(1-s0)*.02,p[2]-v0*2),(c+g*.8,p[1]-.018-(1-s0)*.02,p[2]-v0*.8),(c+g,p[1]-.018-(1-s0)*.02,p[2])],'tg_ridge' if s0==1 else 'tg_dark')
                # rafters: square flying ones with 卍 ends, round ones a row lower and further in; they fan towards the corners
                N=rafs if lv>1 else round(rafs*.7)
                for row,(o,sz) in enumerate(((.955,.042),(.70,.044))):
                    for i in range(N):
                        u=(i+.5)/N*2-1;e=pt(u,0,-thick);b0=(u*R0*tn,-R0,zp);a=[b0[g]+(e[g]-b0[g])*o for g in range(3)];c=[b0[g]+(e[g]-b0[g])*(.02 if row else .60) for g in range(3)]
                        d=V(a)-V(c);d.normalize();s=V((1,0,0));s=(s-d*s.dot(d)).normalized();up=s.cross(d)*1.
                        up=up if up.z>0 else -up;A=V(a)-up*(.012 if row==0 else .092);C_=V(c)-up*(.012 if row==0 else .030);S,D=s*sz,up*sz*2
                        q0=[A-S-D,A+S-D,A+S,A-S];q1=[C_-S-D,C_+S-D,C_+S,C_-S]
                        if row and lv>1:
                            K=8;r=sz*1.05;R_=[A-up*r+s*r*math.cos(2*math.pi*g/K)+up*r*math.sin(2*math.pi*g/K) for g in range(K)];Q=[w-A+C_ for w in R_];u0,u1,v0,v1=cell('raf')
                            b.face(R_,PT,[((u0+u1)/2+(u1-u0)*.47*math.cos(2*math.pi*g/K),(v0+v1)/2+(v1-v0)*.47*math.sin(2*math.pi*g/K)) for g in range(K)])
                            for g in range(K):b.face([R_[(g+1)%K],R_[g],Q[g],Q[(g+1)%K]],'tg_raft',None,True)
                            continue
                        paint(b,q0,'raf' if row else 'fly')
                        for g,h_ in((0,1),(1,2),(3,0)):b.face([q0[h_],q0[g],q1[g],q1[h_]],'tg_raft')
    # hip ridges: pale, with a pierced upper part and a beast half way, running out over the corners; hip rafters painted
    for k in range(n):
        g=math.pi/n;
        with b.at(0,0,0,360*k/n):
            L={2:10,1:7,0:3,-1:0}[lv]
            if L==0:break
            P=[V(pt(1,.985*j/L)) for j in range(L+1)];d=(P[0]-P[1]).normalized();P[0]=P[0]+d*.10+V((0,0,.02));s=V((math.cos(g),math.sin(g),0));s=V((-math.cos(math.pi/2-g)*0+math.cos(g),math.sin(g),0))
            w=.085;hh=[.13 if j==0 else .19 if j/L<.50 else .29 for j in range(L+1)]
            for j in range(L):
                p,q=P[j],P[j+1];z=lambda v:V((0,0,v));a,c=hh[j],hh[j+1]
                for q_ in([p-s*w-z(.05),q-s*w-z(.05),q-s*w+z(c),p-s*w+z(a)],[q+s*w-z(.05),p+s*w-z(.05),p+s*w+z(a),q+s*w+z(c)],[p-s*w+z(a),q-s*w+z(c),q+s*w+z(c),p+s*w+z(a)]):b.face(q_[::-1],'tg_ridge')
                if lv>1 and j>0:
                    for sd in(-1,1):                       # sunk pierced band
                        o=s*sd*(w+.003);f=[p+o+z(a*.35),q+o+z(c*.35),q+o+z(c*.72),p+o+z(a*.72)];b.face(f if sd>0 else f[::-1],'tg_dark')
            p=P[0];z=lambda v:V((0,0,v));b.face([p-s*w-z(.05),p+s*w-z(.05),p+s*w+z(hh[0]),p-s*w+z(hh[0])],'tg_ridge')
            if lv>0 and beast:                             # crouching beast at the step of the ridge
                p=P[L//2-1]+V((0,0,.18));q=(P[L//2-1]-P[L//2]).normalized();
                for a,c,r in((-.10,.10,.075),(.0,.20,.07),(.09,.30,.055),(.17,.33,.035)):
                    K=6;ct=p+q*a+V((0,0,c-.05));R1=[ct+q*r*math.cos(2*math.pi*i/K)+s*r*math.sin(2*math.pi*i/K) for i in range(K)]
                    for i in range(K):b.face([R1[i],R1[(i+1)%K],ct+V((0,0,r*1.25))],'tg_ridge',None,True);b.face([R1[(i+1)%K],R1[i],ct-V((0,0,r*1.6))],'tg_ridge',None,True)
            if lv>=0:                                      # hip rafter under the corner: green, cream-edged, red below
                e=V(pt(1,0,-thick))*1.;c=V((R0*tn*.90,-R0*.90,zp-.02));d=e-c;w=.075;q0=c+d*.97
                for z0,z1,o,mt in((-.02,-.13,.97,'tg_raft'),(-.13,-.24,.74,'tg_raft')):
                    q0=c+d*o;A=[q0+s*w+V((0,0,z1)),q0-s*w+V((0,0,z1)),q0-s*w+V((0,0,z0)),q0+s*w+V((0,0,z0))];B_=[c+s*w+V((0,0,z1)),c-s*w+V((0,0,z1)),c-s*w+V((0,0,z0)),c+s*w+V((0,0,z0))]
                    A=A[1::-1]+A[:1:-1];B_=B_[1::-1]+B_[:1:-1];paint(b,A,'knot')
                    for i,h_ in((0,1),(1,2),(3,0)):b.face([A[h_],A[i],B_[i],B_[h_]],mt)
                    if lv>0:
                        for sd,i in((-1,0),(1,1)):p=A[i];q=B_[i];o_=s*sd*.004;f=[p+o_+V((0,0,.012)),q+o_+V((0,0,.012)),q+o_+V((0,0,.032)),p+o_+V((0,0,.032))];b.face(f if sd>0 else f[::-1],'tg_ridge')
    zt=ze+H
    if lv<0:b.lathe([(.22,zt-.1),(.12,zt+.25),(.2,zt+.6),(0,zt+.95)],'tg_ridge',5);return zt
    F=[(.34,zt-.12),(.34,zt+.02),(.25,zt+.05),(.25,zt+.10),(.17,zt+.13),(.17,zt+.30),(.25,zt+.34),(.25,zt+.40),(.13,zt+.45),(.16,zt+.50),(.235,zt+.62),(.255,zt+.74),(.225,zt+.87),(.13,zt+.97),(0,zt+1.0)]
    b.lathe(F if lv>0 else F[::2]+[F[-1]],'tg_ridge',{2:20,1:10,0:6}[lv]);return zt
def lat(b,x0,x1,z0,z1,y,lv,step=.34,frame='tg_red',bars='tg_lat',t=.030):
    """framed lattice, bars broken like brickwork"""
    for a,c,e,f in((x0,x1,z0,z0+2*t),(x0,x1,z1-2*t,z1),(x0,x0+2*t,z0+2*t,z1-2*t),(x1-2*t,x1,z0+2*t,z1-2*t)):b.box(a,c,y-.03,y+.03,e,f,frame)
    a0,a1,e0,e1=x0+2*t,x1-2*t,z0+2*t,z1-2*t
    if lv<1:
        b.box(a0,a1,y-.008,y+.008,(e0+e1)/2-.02,(e0+e1)/2+.02,bars,'we');return
    n=max(2,round((a1-a0)/step));w=(a1-a0)/n;h=e1-e0;g=.011;k='' if lv>1 else 'n';D=lambda p,q,r,s:b.box(p,q,y-.014,y+.014,r,s,bars)
    for f in(.34,.66):D(a0,a1,e0+h*f-g,e0+h*f+g)
    for i in range(n):
        x=a0+w*i
        if i:D(x-g,x+g,e0,e0+h*.34);D(x-g,x+g,e0+h*.66,e1)
        D(x+w/2-g,x+w/2+g,e0+h*.34,e0+h*.66)
        if lv>1:D(x+w*.18-g,x+w*.18+g,e0,e0+h*.34);D(x+w*.82-g,x+w*.82+g,e0+h*.66,e1)
def _post4(b,x,y,z0,z1,h,m,lv):
    """square post with hollowed corners"""
    if lv<1:b.box(x-h,x+h,y-h,y+h,z0,z1,m,'bt');return
    c=.026;P=[(x-h,y-h+c),(x-h+c,y-h+c),(x-h+c,y-h),(x+h-c,y-h),(x+h-c,y-h+c),(x+h,y-h+c),(x+h,y+h-c),(x+h-c,y+h-c),(x+h-c,y+h),(x-h+c,y+h),(x-h+c,y+h-c),(x-h,y+h-c)] if lv>1 else [(x-h,y-h+c),(x-h+c,y-h),(x+h-c,y-h),(x+h,y-h+c),(x+h,y+h-c),(x+h-c,y+h),(x-h+c,y+h),(x-h,y+h-c)]
    b.prism(P,z0,z1,m,False)
def ziqing(b,lv):
    A=2.10;h=1.00;t=.16;zb=2.88;H3=.70;zt=zb+H3                                   # post lines; breast wall; underside and height of the three painted members
    if lv<0:
        for x in(-A,A):
            for y in(-A,A):b.box(x-.09,x+.09,y-.09,y+.09,0,zb,'tg_green','bt')
        b.box(-A-.1,A+.1,-A-.1,A+.1,zb,zt,'tg_lat','bt');b.box(-A-t,A+t,-A-t,A+t,0,.9,'tg_dark','b');roof(b,4,2.95,A+.05,zt+.02,1.45,.42,.05,lv,zt+.10);return
    F_=.30;b.box(-A,A,-A,A,.0,F_,'tg_floor','bnsew')
    for x in(-A,A):
        for y in(-A,A):_post4(b,x,y,0,zt-.02,.088,'tg_green',lv)
    for k in range(4):
        with b.at(0,0,0,90*k):
            y=-A;w=A-.08;X=A+.13
            # blue beam, red board, green purlin; outside face painted as one picture, inside the landscape one
            for z0,z1,d in((zb,zb+.27,.085),(zb+.27,zb+.45,.06),(zb+.45,zt,.085)):
                a,c=(z0-zb)/H3,(z1-zb)/H3;q=lambda s,yy:[(-A,yy,z0),(A,yy,z0),(A,yy,z1),(-A,yy,z1)] if s else [(A,yy,z0),(-A,yy,z0),(-A,yy,z1),(A,yy,z1)]
                paint(b,q(1,y-d),'q_out',0,(0,1),(a,c));paint(b,q(0,y+d),'q_in',0,(0,1),(a,c))
                if d>.07:b.face([(-A,y-d,z1),(A,y-d,z1),(A,y+d,z1),(-A,y+d,z1)],'tg_lat')
                for zz,o in((z0,1),):
                    if o and z0==zb:
                        for i in range(2):paint(b,[(-A+A*i,y+d,zz),(A*i,y+d,zz),(A*i,y-d,zz),(-A+A*i,y-d,zz)],'under')
                    elif z0>zb+.4:b.face([(-A,y+d,zz),(A,y+d,zz),(A,y-d,zz),(-A,y-d,zz)],'tg_lat')
            for s in(-1,1):                                                     # members crossing at the corner: carved cloud ends
                for z0,z1,n in((zb+.02,zb+.25,'shoe'),(zb+.47,zt-.02,'knot')):
                    x0=s*(A+.05);x1=s*(A+.40);P=[(x0,z0),(x1-s*.08,z0+.02),(x1,z0+.10),(x1-s*.03,z1-.05),(x1-s*.10,z1),(x0,z1)];P=P if s>0 else P[::-1]
                    b.xz(P,y-.06,y+.06,'tg_lat')
                    if lv>0:
                        for sd in(-1,1):yy=y+sd*.063;q=[(min(x0,x1)+.04,yy,z0+.02),(max(x0,x1)-.04,yy,z0+.02),(max(x0,x1)-.04,yy,z1-.02),(min(x0,x1)+.04,yy,z1-.02)];paint(b,q if sd<0 else [q[1],q[0],q[3],q[2]],n)
            # breast wall
            segs=((-A-t,-.55),(.55,A+t)) if k==0 else ((-A+t,A-t),)
            for x0,x1 in segs:
                e='' if k in(0,2) else 'we';b.box(x0,x1,y-t,y+t,0,h-.13,'tg_dark' if lv<1 else 'tg_cope','bt'+e);b.box(x0-(.03 if k==0 else 0),x1+(.03 if k==0 else 0),y-t-.035,y+t+.035,h-.13,h,'tg_cope',e)
                if lv<1:continue
                for sd in(-1,1):
                    n=1 if k==0 else 2;W=(x1-x0)/n;yy=y+sd*(t+.006)
                    for i in range(n):
                        a,c=x0+W*i+(.13 if k==0 else .05),x0+W*(i+1)-(.13 if k==0 else .05);z0,z1=(.12 if sd<0 else .38),h-.17;q=[(a,yy,z0),(c,yy,z0),(c,yy,z1),(a,yy,z1)];paint(b,q if sd<0 else [q[1],q[0],q[3],q[2]],'brick' if c-a>1.4 else 'brick2')
    # way in: floor stone and one step
    b.box(-.55,.55,-A-t-.42,-A+t,0,.16,'g_granite','b');b.box(-.55,.55,-A-t,-A+t,.16,F_,'g_granite','b')
    # inside: red beams cutting the corners, upper frame, rafters to the hanging post with the striped ball
    m='tg_beam';zz=zt-.02;q=.075
    for k in range(4):
        with b.at(0,0,0,90*k):
            with b.at(-A/2-.0,-A/2,0,-45):b.box(-A*.72,A*.72,-q,q,zz-.02,zz+.17,m)
            with b.at(0,0,0,45):b.box(.10,1.45,-.05,.05,0,0,m) if 0 else None
            y=-A*.52;b.box(-A*.52,A*.52,y-.05,y+.05,zz+.34,zz+.50,m)
            for s in(-1,1):
                if s>0:p=(A*.50,y,zz+.17);b.box(p[0]-.05,p[0]+.05,y-.05,y+.05,zz+.10,zz+.36,m)
            b.tube((-1.07,-1.07,zz+.40),(-.06,-.06,zz+1.02),.055,m,4)
    b.lathe([(.06,zz+.50),(.075,zz+.52),(.075,zz+1.25)],m,8 if lv>1 else 6)
    ns=16 if lv>1 else 8;u0,u1,v0,v1=cell('pearl');Pr=[(0,zz+.30),(.07,zz+.315),(.115,zz+.37),(.125,zz+.43),(.10,zz+.49),(.06,zz+.53)]
    for i in range(ns):
        for j,((r0,z0),(r1,z1)) in enumerate(zip(Pr,Pr[1:])):
            a,c=2*math.pi*i/ns,2*math.pi*(i+1)/ns;P=[(r0*math.cos(a),r0*math.sin(a),z0),(r0*math.cos(c),r0*math.sin(c),z0),(r1*math.cos(c),r1*math.sin(c),z1),(r1*math.cos(a),r1*math.sin(a),z1)];f=(i%4)/4;g=f+.25;w=j/5;x=(j+1)/5
            UV=[(u0+(u1-u0)*f,v0+(v1-v0)*w),(u0+(u1-u0)*g,v0+(v1-v0)*w),(u0+(u1-u0)*g,v0+(v1-v0)*x),(u0+(u1-u0)*f,v0+(v1-v0)*x)];b.face(P[1:] if r0==0 else P,PT,UV[1:] if r0==0 else UV,True)
    # board inside, hanging on the red beam of the far side, read by who comes in (清華大學自清亭.jpg)
    b.push(Matrix.Translation((0,A*.52-.09,zz+.02))@Matrix.Rotation(math.radians(14),4,'X'));b.box(-.66,.66,-.03,.03,0,.50,'tg_black')
    for x in(-.45,.45):b.box(x-.02,x+.02,.0,.16,.36,.44,'tg_black')            # iron stays to the beam
    if lv>0:
        import z_gongzi as G;text(b,'自清亭',0,-.031,.155,.235,'tg_gold',G.XING,.008,1.12)
        if lv>1:
            for i,c in enumerate('紀念朱自清先生'):text(b,c,-.575,-.031,.42-.050*i,.044,'tg_gold',G.KAI,.004)
            for i,c in enumerate('逝世三十周年'):text(b,c,-.515,-.031,.42-.050*i,.044,'tg_gold',G.KAI,.004)
            for i,c in enumerate('一九七八年八月'):text(b,c,.575,-.031,.42-.050*i,.044,'tg_gold',G.KAI,.004)
            for i,c in enumerate('清華大學'):text(b,c,.515,-.031,.36-.056*i,.050,'tg_gold',G.KAI,.004)
        for s in(-1,1):paint(b,[(s*.38-.05,-.036,-.05),(s*.38+.05,-.036,-.05),(s*.38+.05,-.036,.05),(s*.38-.05,-.036,.05)],'fly')
    b.pop()
    roof(b,4,2.95,A+.02,zt+.04,1.50,.50,.055,lv,zt+.13,.10,24)
def wen(b,lv):
    n=6;R=2.15;tn=math.tan(math.pi/n);ap=R*math.cos(math.pi/n);w=2*ap*tn;pl=.36;zb=pl+2.92;hb=.40;zt=zb+hb;C=[(R*math.cos(2*math.pi*(k+.5)/n-math.pi/2),R*math.sin(2*math.pi*(k+.5)/n-math.pi/2)) for k in range(n)]
    B0=[(x*1.33,y*1.33) for x,y in C]
    if lv<0:
        b.prism(B0,0,pl,'tg_stone')
        for x,y in C:b.box(x-.1,x+.1,y-.1,y+.1,pl,zt,'tg_red','bt')
        roof(b,6,2.72,ap,zt+.02,1.35,.5,.05,lv,zt+.08);return
    b.prism(B0,0,pl-.08,'tg_stone',False);b.prism([(x*1.015,y*1.015) for x,y in B0],pl-.08,pl,'tg_stone',True,True)
    S=20 if lv>1 else 9 if lv>0 else 6
    for x,y in C:b.lathe([(.20,pl),(.20,pl+.04),(.155,pl+.10)],'tg_stone',S,x,y) if lv>0 else None;b.lathe([(.125,pl+(.09 if lv>0 else 0)),(.118,zt)],'tg_red',S,x,y)
    for k in range(n):
        with b.at(0,0,0,360*k/n):
            y=-ap;W=w-.22
            q=[(-w/2,y-.085,zb),(w/2,y-.085,zb),(w/2,y-.085,zt),(-w/2,y-.085,zt)];paint(b,q,'w_a' if k%2 else 'w_b')
            q=[(w/2,y+.085,zb),(-w/2,y+.085,zb),(-w/2,y+.085,zt),(w/2,y+.085,zt)];paint(b,q,'w_b' if k%2 else 'w_a')
            b.face([(-w/2,y+.085,zb),(w/2,y+.085,zb),(w/2,y-.085,zb),(-w/2,y-.085,zb)],'tg_red');b.face([(-w/2,y-.085,zt),(w/2,y-.085,zt),(w/2,y+.085,zt),(-w/2,y+.085,zt)],'tg_red')
            lat(b,-W/2,W/2,zb-.42,zb-.0,y,lv)
            for s in(-1,1):b.xz([(s*W/2,zb-.42),(s*(W/2-.34),zb-.42),(s*(W/2-.25),zb-.49),(s*(W/2-.12),zb-.53),(s*(W/2-.04),zb-.68),(s*W/2,zb-.68)][::-s],y-.018,y+.018,'tg_lat')
            top=pl+.60
            if k in(0,3):                                                    # way in on two sides: two short pieces of railing
                g=W*.31
                for s in(-1,1):
                    a,c=sorted((s*W/2,s*(W/2-g)));lat(b,a,c,pl+.06,top-.04,y,lv,.30);b.box(a,c,y-.11,y+.11,top-.04,top,'tg_red')
            else:lat(b,-W/2,W/2,pl+.06,top-.04,y,lv,.30);b.box(-W/2,W/2,y-.13,y+.13,top-.04,top,'tg_red')
        a=2*math.pi*(k+.5)/n-math.pi/2
        with b.at(0,0,0,math.degrees(a)):                                    # beams crossing at the column: carved ends outwards
            for z0,z1,r in((zb+.02,zb+.17,R+.42),(zb+.20,zt+.0,R+.52)):
                b.xz([(R-.02,z0),(r-.10,z0),(r,z0+.05),(r-.03,z1-.04),(r-.12,z1),(R-.02,z1)],-.055,.055,'tg_lat')
                if lv>0:
                    for sd in(-1,1):yy=sd*.058;q=[(R+.1,yy,z0+.01),(r-.03,yy,z0+.01),(r-.03,yy,z1-.01),(R+.1,yy,z1-.01)];paint(b,q if sd<0 else [q[1],q[0],q[3],q[2]],'shoe')
    for k in range(3):
        with b.at(0,0,0,60*k+30):b.box(-ap*1.05,ap*1.05,-.075,.075,zt+.02+.004*k,zt+.20+.004*k,'tg_red')
    with b.at(0,0,pl):                                                       # step on both open sides
        for r in(0,180):
            with b.at(0,0,0,r):b.box(-.75,.75,-ap*1.33-.40,-ap*1.33,-pl,-pl/2,'tg_stone','b')
    # bell: eight waves in the lip, raised bands and panels (聞亭古鐘.jpg)
    z=zb-1.98;pr=[(.61,0),(.555,.14),(.50,.42),(.462,.80),(.44,1.15),(.40,1.36),(.30,1.50),(.12,1.575),(0,1.59)];nn={2:72,1:24,0:12}[lv];zz={2:[0,.05,.10,.16,.24,.33,.36,.39,.42,.70,.73,.76,.79,.82,1.10,1.30,1.33,1.36,1.44,1.50,1.55,1.59],1:[0,.12,.36,.74,.82,1.33,1.50,1.59],0:[0,.4,1.35,1.59]}[lv]
    f=lambda q:next(a+(c-a)*(q-u)/(v-u) for (a,u),(c,v) in zip(pr,pr[1:]) if q<=v+1e-9)
    def bp(i,q):
        a=2*math.pi*i/nn;wv=max(0,1-q/.34)**1.4;s=math.cos(8*a) if lv>0 else 0;r=f(q)+.02*wv*(1+s)
        if lv>1:
            r+=.012*(q in(.36,.73,.79,1.33))+(.008*(abs((a*8/(2*math.pi)+.5)%1-.5)>.44) if .4<q<1.32 else 0)
        return (r*math.cos(a),r*math.sin(a),z+q-.10*wv*max(s,-.4))
    for i in range(nn):
        for p,q in zip(zz,zz[1:]):
            F=[bp(i,p),bp(i+1,p),bp(i+1,q),bp(i,q)];b.face(F if q<1.589 else F[:3],'tg_bell',None,True)
            if q<=.83 or lv<1:b.face([tuple(v*(.92 if j<2 else 1) for j,v in enumerate(c)) for c in(F if q<1.589 else F[:3])[::-1]],'tg_bell',None,True)
        P=bp(i,0),bp(i+1,0);Q_=[tuple(v*(.92 if j<2 else 1) for j,v in enumerate(c)) for c in P];b.face([P[1],P[0],Q_[0],Q_[1]],'tg_bell')
    if lv>0:
        P=[(-.13,z+1.55),(-.12,z+1.74),(0,z+1.82),(.12,z+1.74),(.13,z+1.55)]
        for p,q in zip(P,P[1:]):b.tube((p[0],0,p[1]),(q[0],0,q[1]),.045,'tg_bell',6)
        b.tube((0,0,z+1.78),(0,0,zt+.05),.022,'tg_black',6)
        import z_gongzi as G;b.push(Matrix.Translation((0,ap-.16,zt-.02))@Matrix.Rotation(math.radians(12),4,'X')@Matrix.Translation((0,0,-.40)));b.box(-.50,.50,-.022,.022,0,.36,'tg_black');text(b,'聞亭',0,-.023,.09,.215,'tg_gold',G.XING,.008,1.3);b.pop()
    roof(b,6,2.72,ap+.02,zt+.05,1.32,.62,.06,lv,zt+.12,.10,12)
def build():
    import b_shuimu;LV_=LV;O=[]
    for i,f in enumerate((ziqing,wen)):
        b=B(f.__name__)
        with b.at(9*i,0,0,0):f(b,LV_)
        O.append(b.build());print('STAT',f.__name__,LV_,sum(len(p.vertices)-2 for p in O[-1].data.polygons),flush=True)
    return O
