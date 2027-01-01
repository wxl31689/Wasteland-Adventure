"""Shape the first web space and transport the thumbnail over the finger pad in cup coordinates."""
import numpy as np

def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)

def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def axes(t,n):
    first=unit(t)
    second=unit(np.cross(n,first))
    return np.stack((first,second,np.cross(first,second)),axis=-1)

def power(r,t):
    angle=np.arccos(np.clip((np.trace(r)-1)/2,-1,1))
    if angle<1.e-6:return np.eye(3)
    a=unit(np.array([r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1]]))
    x,y,z=a
    skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+np.sin(t*angle)*skew+(1-np.cos(t*angle))*(skew@skew)

def sculpt(q,faces):
    rest=q['Basis']
    x,y,z=rest.T
    ids=np.arange(len(x))
    nail=slice(22939,23197)
    skin=(ids<21907)&(y<-45.5)
    focus=(ids<21907)&(x>31)&(x<122)&(y<-34)
    focus[nail]=True
    alpha=ramp(38,83,x)*ramp(-41.5,-48.2,y)
    alpha*=ramp(-40.5,-45.8,y)
    alpha[nail]=1
    def centre(p,d):return p[skin&(abs(x-d)<3.4)].mean(0)
    def frame(p):
        return axes(centre(p,113)-centre(p,87),p[nail].mean(0)-centre(p,102))
    ref=frame(rest)
    basis=centre(rest,88)
    # UE contact is at (82.5,0,-62) mm with a 90 degree roll.
    ang=np.radians(-5.8)
    yaw=np.radians(-22.)
    c,s=np.cos(yaw),np.sin(yaw)
    a,h=np.cos(ang),np.sin(ang)
    rot=np.array([[c*a,h*c,-s],[s*a,h*s,c],[h,-a,0.]])
    pivot=np.array([82.5,0.,-62.])
    anchor=np.array([0.,0.,56.5])
    def local(p):return (p-pivot)@rot.T+anchor
    def world(p):return (p-anchor)@rot+pivot
    # The extensor surface should face the player. The contact pad, not the
    # nail plate, bears the load. Keep the distal phalanx and nail rigid.
    cage=axes(np.array([-.12,-.94,-.32]),np.array([-.87,.05,.51]))
    held=axes(np.array([-.015,-.88,-.48]),np.array([-.94,.01,.32]))
    # Spread opposition across the four approach intervals.
    initial=frame(local(q['Relax']))
    end=cage@initial.T
    poses={'Unfold1':.125,'Unfold2':.25,'Unfold3':.375,'Fan':.5,
        'Oppose1':.625,'Oppose2':.75,'Oppose3':.875}
    loads={'Cage':0.,'CupTouch':.24,'Wrap':.49,'CupLoad':.78,'Cup':1.,'Peel':.46}
    for name,t in {**poses,**loads}.items():
        base=local(q[name])
        goal=base.copy()
        origin=centre(base,88)
        if name in loads:
            orient=power(held@cage.T,t)@cage
            origin+=np.array([-.45,-2.4,0.])*t
        else:
            orient=power(end,t)@initial
        rigid=(rest-basis)@ref@orient.T+origin
        # Thicken the proximal shaft from the thenar side. Keep the pads away
        # from the cup wall even when the wrist is changing direction.
        w=alpha[focus,None]
        goal[focus]=(1-w)*base[focus]+w*rigid[focus]
        if name in loads:
            distal=((ids<21907)&(x>=80)&(y<-47))
            r=np.linalg.norm(goal[distal,:2],axis=1).min()
            goal[focus,0]-=(46.47-r)*ramp(63,79,x[focus])*ramp(-42,-47,y[focus])
            part=goal[focus]
            extent=ramp(34,58,x[focus])*ramp(85,66,x[focus])*ramp(-42,-48,y[focus])
            part[:,2]+=extent*(2.25*np.tanh((part[:,2]-origin[2]-(88-x[focus])*.63)/5.)-1.4)
            radius=np.linalg.norm(part[:,:2],axis=1)
            pad=np.maximum(0,46.42-radius)*ramp(38,48,x[focus])*ramp(-41,-46,y[focus])*ramp(86,79,x[focus])
            part[:,:2]+=unit(part[:,:2])*pad[:,None]
            goal[focus]=part
        # Smooth the saddle only, leaving nail, tip and load-bearing area rigid.
        subset=faces[faces.max(axis=1)<21907]
        i,j=subset.ravel(),subset[:,[1,2,0]].ravel()
        active=(x[i]>31)&(x[i]<87)&(y[i]<-34)
        i,j=i[active],j[active]
        counts=np.bincount(i,minlength=len(x)).clip(1)
        a=.75*ramp(32,46,x)*ramp(87,71,x)*ramp(-34,-45,y)*(ids<21907)
        for _ in range(17):
            avg=np.stack([np.bincount(i,weights=val[j],minlength=len(x))/counts for val in goal.T],1)
            goal+=a[:,None]*(avg-goal)
        if name in loads:
            # Preserve clearance at the lip after relaxing the proximal skin.
            near=(ids<21907)&(x>32)&(x<89)&(y<-30)
            patch=goal[near]
            r=np.linalg.norm(patch[:,:2],axis=1)
            blend=ramp(-30,-41,y[near])*ramp(32,45,x[near])*ramp(89,79,x[near])
            shift=np.logaddexp(0.,(46.95-r)*2.2)/2.2
            patch[:,:2]+=unit(patch[:,:2])*(blend*shift)[:,None]
            goal[near]=patch
        # Support the web from the thenar eminence. Extend its lower contour
        # without translating the pad or the part of the thumb carrying the nail.
        support=np.exp(-((x-40.)/22.)**2-((y+45.)/24.)**2)
        support*=ramp(1.,-22.,z)*ramp(4.,-41.,y)*ramp(84.,66.,x)*ramp(0.,24.,x)*(ids<21907)
        amount=1. if name in loads else ramp(.52,1.,t)
        delta=amount*support[:,None]*np.array([-6.,1.7,-10.5])
        affected=focus|(support>0)
        adjusted=world(goal[affected]+delta[affected])
        q[name][affected]=adjusted
        # Relax the palmar transition across actual topological neighbours.
        ease=ramp(6,25,x)*ramp(77,55,x)*ramp(6,-23,y)*ramp(-6,-20,z)*(ids<21907)
        i,j=subset.ravel(),subset[:,[1,2,0]].ravel()
        active=ease[i]>0.
        i,j=i[active],j[active]
        counts=np.bincount(i,minlength=len(x)).clip(1)
        shape=q[name]
        for _ in range(22):
            avg=np.stack([np.bincount(i,weights=val[j],minlength=len(x))/counts for val in shape.T],1)
            shape+=.73*amount*ease[:,None]*(avg-shape)
