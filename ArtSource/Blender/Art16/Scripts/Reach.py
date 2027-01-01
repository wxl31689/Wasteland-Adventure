"""Retarget hand shapes in bind space. Every contact channel is local to the prop."""
import numpy as np

def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3-2*t)
def pts(key):
    p=np.empty(len(key.data)*3,'f')
    key.data.foreach_get('co',p)
    return p.reshape((-1,3)).astype(float)*[1000.,-1000.,1000.]
def put(key,p):
    assert np.isfinite(p).all()
    key.data.foreach_set('co',(p*[.001,-.001,.001]).astype('f').ravel())
def sculpt(obj):
    keys=obj.data.shape_keys.key_blocks
    P=pts(keys[0])
    x,y,z=P.T
    ids=np.arange(len(x))
    home='CupLoad' in keys
    hand=(x>-62)&(x<195)
    skin=hand.astype(float)*ramp(-62,-18,x)
    distance=np.hypot(y,z)
    radial=np.stack((np.zeros_like(x),y,z),axis=1)/np.maximum(distance[:,None],.1)
    theta=np.arctan2(z,y)
    bell=lambda d:np.exp(-d*d)
    # Tailor a fitted cuff, compress the inflated forearm and gather folds along the inner seam.
    sleeve=ramp(-56,-106,x)*ramp(-516,-445,x)
    fluting=2.15*np.cos(theta*3+.013*x)+.64*np.cos(theta*7-.034*x)
    for anchor,twist in [(-105,9),(-146,-26),(-193,28),(-315,-21)]:
        line=x-anchor+twist*np.sin(theta-.64)
        fluting+=3.45*bell(line/10)-1.7*bell((line-11)/7)
    delta=radial*(sleeve*(fluting-.064*distance))[:,None]
    # Thenar wedge and dorsal knuckle arches meet a narrower wrist.
    fossa=bell((x-18)/32)*bell((y+18)/15)*ramp(1,-14,z)
    wrist=bell((x+9)/17)*skin
    delta-=radial*(wrist*.95)[:,None]
    delta[:,2]-=skin*(1.62*fossa+.77*bell((x-51)/30)*bell((y-24)/12)*ramp(1,-12,z))
    for i,centre in enumerate([-30,-10,10,30]):
        d=y-centre
        knuckle=bell((x-78+[0,-4,-1,7][i])/9)*bell(d/7)
        delta[:,2]+=skin*knuckle*ramp(3,12,z)*(1.43-i*.13)
        delta[:,2]-=.44*skin*bell((x-91+.45*np.cos(d))/2.1)*bell(d/7)*ramp(6,10,z)
    if home:delta[21907:23197]=0
    q={k.name:pts(k)+delta for k in keys}
    extra={}
    if home:
        # Distribute closure across the four phalangeal strips and thumb. The inbetweens
        # contain the nail vertices, so a fingertip never leaves its own nail behind.
        thumb=ramp(-40,-47,y)
        phase=np.interp(y,[-35,-15,6,31],[-.065,-.098,.044,.139])
        phase=phase*(1-thumb)+.055*thumb
        phase*=ramp(53,93,x)*((1-thumb)+thumb*ramp(80,98,x)*.46)
        def delayed(a,h,p,k,strength):
            x0,x1=q[a],q[h]
            f=(phase*strength)[:,None]
            # Preserve the measured central pose and vary only the timing of distal movement.
            q[k]=q[k]+f*(x0-x1)*4*p*(1-p)
        for a,h,span,loose in [('Cage','Cup',['CupTouch','Wrap','CupLoad'],'Peel'),
                ('Hook','Phone',['PhoneTouch','Catch','PhoneLoad'],'Loosen'),
                ('KnobReady','Knob',['KnobTouch','Seat','KnobLoad'],'Free')]:
            for j,key in enumerate(span):
                delayed(a,h,(j+1)*.25,key,.84 if h!='Phone' else .72)
            delayed(h,a,.5,loose,-.7)
        for a,h,stem in [('Relax','Fan','Unfold'),('Fan','Cage','Oppose'),('Relax','Hook','PreHook'),
                         ('Relax','KnobReady','PreKnob'),('Relax','Slide','ReachNote'),('Slide','Tuck','Below')]:
            for j in [1,2,3]:
                delayed(a,h,j*.25,stem+str(j),.68 if stem!='Below' else .25)
        # Rigid rotation of the distal thumb, blended into the saddle. Fit the entire
        # tuft and its nail to a single frame per shape, preserving their relative thickness.
        distal=(ids<21907)&(y<-46.8)&(x>87.7)
        assert distal.sum()>90
        weight=ramp(82.0,96.,x)*ramp(-44.8,-46.6,y)*ramp(130,117.5,x)
        weight[21907:]=0
        weight[22939:23197]=1
        basis=q['Basis']
        centre=basis[distal].mean(0)
        for name,target in q.items():
            if name=='Basis':continue
            origin=target[distal].mean(0)
            a,b,c=np.linalg.svd((basis[distal]-centre).T@(target[distal]-origin))
            a[:,-1]*=np.sign(np.linalg.det(a@c))
            transform=a@c
            rigid=(basis-centre)@transform+origin
            target+=(rigid-target)*weight[:,None]
        # Zero-centred corrective deltas. They do not compete with absolute grasp weights.
        for name,held,amount in [('CupPressure','Cup',1.),('KnobPressure','Knob',1.32),
                                ('PhonePressure','Phone',.88),('PageSupport','Paper',.64)]:
            p=q[held]
            displacement=np.zeros_like(P)
            # Anchor pads; let extensor tendons, thenar and wrist change under load.
            ridges=sum(bell((y-c*(.28+x*.008))/4) for c in (-30,-10,10,30))
            displacement[:,2]=amount*skin*(1.5*ridges*bell((x-50)/35)*ramp(3,12,z)*ramp(88,60,x)-fossa)
            displacement[:,1]-=amount*.9*skin*ramp(-4,-29,y)*bell((x-37)/22)*ramp(70,46,x)
            displacement[21907:23197]=0
            if name=='PageSupport':
                # The ring and little fingers trail the pinch, rolling toward the palm.
                follow=ramp(2,27,y)*ramp(83,148,x)*ramp(-20,8,z)
                displacement+=follow[:,None]*np.array([-2.4,-1.,-3.2])
            extra[name]=displacement
        extra['CuffFollow']=radial*(np.cos(theta*2+.018*x)*sleeve*2.2)[:,None]
        # Fingernail width and nail-bed offset must not collapse during opposition.
        nail=slice(22939,23197)
        width=lambda p:float(np.sqrt(np.var(p[nail],axis=0).sum()))
        err=max(abs(width(p)-width(basis)) for p in q.values())
        assert err<.02,err
    for key in keys:
        key.value=0
        put(key,q[key.name])
    obj.data.vertices.foreach_set('co',(q['Basis']*[.001,-.001,.001]).astype('f').ravel())
    for k,d in extra.items():
        key=obj.shape_key_add(name=k,from_mix=False)
        put(key,q['Basis']+d)
        key.value=0
    obj.data.update()
    return dict(poses=[k.name for k in keys][1:],changed=int((np.linalg.norm(delta,axis=1)>.025).sum()),
                nailRmsMM=err if home else None,method='Anatomy, fitted cuff, opposition and load shapes' if home else 'Anatomy and fitted cuff')
