"""Anatomical UV landmarks and a reproducible PBR atlas for Mercer's right hand.
Coordinates are centimetres in the undeformed wrist frame, +Z dorsal.
"""
import struct
import zlib
import numpy as np

FINGERS = [(9.65,-3.03,7.90,1.03,-.047), (10.06,-.84,8.47,1.04,-.009),
           (9.62,1.34,7.88,.982,.045), (8.53,3.27,6.41,.84,.113)]
SIZE = 2048
TILES = dict(back=(0,0,2048,1136), palm=(0,1136,1184,656), cloth=(1184,1136,864,912),
             nail=(0,1792,384,256), button=(384,1792,256,256), thread=(640,1792,256,256),
             trim=(896,1792,288,256))


def fade(a,b,t):
    w = np.clip((t-a)/(b-a),0,1)
    return w*w*(3-2*w)


def bell(x):
    return np.exp(-np.minimum(x*x,50.))


def uv(key, u, v):
    i,j,w,h = TILES[key]
    return ((i+8+(w-16)*u)/SIZE, 1-(j+8+(h-16)*v)/SIZE)


def venous(x,y):
    # A dorsal network that branches at the bases of the fingers, under the skin.
    field = np.zeros_like(x)
    for xs,ys,r in [
        ([-6,-1,.7,1.6,2.5,3.7,4.6,6.1,7.5,8.8],
         [1.7,1.52,1.78,1.62,1.75,1.48,.73,.46,.19,-.05],.118),
        ([2.55,3.2,4.1,5.1,6.1,7.3,8.1],[1.74,1.89,2.37,2.56,2.44,2.21,2.25],.089),
        ([-5,-1,.5,2,3.6,4.5,5.6,6.5,7.2,8.75],
         [-1.82,-1.54,-1.43,-1.64,-1.44,-1.39,-1.66,-1.64,-1.94,-2.13],.095),
        ([.3,1.5,2.1,2.7,3.8,4.6,5.75],[-1.45,-1.12,-.74,-.09,.35,.7,.49],.071),
        ([-3,-.2,1.4,2.1,2.45,3,4.4],[-1.5,-1.45,-1.55,-1.8,-2.31,-2.63,-3.26],.081)]:
        p = np.interp(x,xs,ys).astype(x.dtype)
        p += .038*np.sin(3.48*x+ys[0])+.018*np.sin(8*x)
        width = r*(1+.18*np.cos(x*4.47))
        line = bell((y-p)/width)*fade(xs[0],xs[0]+.72,x)*fade(xs[-1],xs[-1]-1.42,x)
        field = np.maximum(field,line)
    return field


def write_png(file, rgb):
    def chunk(name, raw):
        return struct.pack('>I',len(raw))+name+raw+struct.pack('>I',zlib.crc32(name+raw))
    hdr = struct.pack('>IIBBBBB',SIZE,SIZE,8,2,0,0,0)
    stream = b''.join(b'\0'+row.tobytes() for row in rgb)
    file.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',hdr)+chunk(b'IDAT',zlib.compress(stream,6))+chunk(b'IEND',b''))


def field(rng,u,v,w,h):
    values = rng.standard_normal((h+1,w+1),dtype='f')
    def interp(z,n):
        a = np.clip(z*n,0,n-.0001)
        idx = np.floor(a).astype('i')
        f = a-idx.astype('f')
        return idx,f*f*(3-2*f)
    x,i = interp(u,w)
    y,j = interp(v,h)
    return (1-j)*((1-i)*values[y,x]+i*values[y,x+1])+j*((1-i)*values[y+1,x]+i*values[y+1,x+1])


def skin(rng,u,v,back):
    x,y = u*26.5-7.25,v*13.1-8.15
    grid = lambda n:field(rng,u,v,n,max(3,n//2))
    large, mid, fine, cell = (grid(n) for n in (12,62,214,682))
    pores = rng.standard_normal(x.shape,dtype='f')
    red, shade, folds, tendon, folds_edge = (np.zeros_like(x) for _ in range(5))
    veins = venous(x,y) if back else np.zeros_like(x)
    for i,(k,cy,length,r,tilt) in enumerate(FINGERS):
        delta = x-k
        across = (y-cy-tilt*delta)/r
        line = cy*(.45+.55*x/k)+.055*np.sin(1.2*x+i)
        tendon += bell((y-line)/.39)*bell((x-5.55)/4.3)
        red += .86*bell((x-k+.18)/1.08)*bell(across/.83)
        shade += bell((x-k+.4)/.95)*bell((abs(across)-.977)/.24)
        for joint,weight,width in [(0,.47,.91),(.45,.92,.8),(.736,.72,.65)]:
            z = delta-length*joint
            red += weight*bell(z/.66)*bell(across/width)
            strength = bell((across/width)**2)*bell(z/.56)
            line = z+.16*across**2+.035*np.sin(across*6+i*1.7)+.015*fine+.008*cell
            if not back: line = z-.16*across**2+.14+.022*fine
            for n,alpha in [(-2,.35),(-1,.7),(0,1),(1,.8),(2,.32)]:
                seam = line+n*(.104+.035*np.cos(4*across+.8*n))+.015*np.sin(7*across+n)
                a = alpha*weight*strength*(.79+.21*np.sin(5*across+n+.49*mid))
                folds += a*bell(seam/.023)
                folds_edge += a*bell((seam-.039)/.027)
        red += .74*bell((delta-.95*length)/.67)*bell(across/.87)
    red += .89*bell((x-8.66)/.68)*bell((y+6.4)/1.02)+.64*bell((x-11.0)/.67)*bell((y+6.6)/1.08)
    for pos in (8.57,8.75,8.94):
        folds += .62*bell((x-pos+.09*np.sin(y*5)+.018*fine)/.035)*bell((y+6.4)/.94)
    if not back:
        for k,cy,length,r,tilt in FINGERS:
            for q in (.45,.742,.9):
                red += .21*bell((x-k-q*length)/.62)*bell((y-cy)/.89)
        for l in [x-7.23+.105*(y+1.9)**2,x-5.95-.20*y,x-5.47+.24*(y+3.42)**2,x-.15-.062*y*y,x+.16-.046*y*y]:
            folds += .74*bell((l+.029*mid)/.058)*bell(y/3.4)
    # Pigment, capillary variation, follicles and fine cross-hatched skin lines.
    freckles = np.clip((fine*.63+cell*.44+.23*mid-1.49)*2,0,1)
    net = np.sin(56*x+35*y+4*large+2.6*mid+.96*fine)
    net2 = np.sin(49*x-41*y+3.4*mid+1.15*fine)
    grain = np.minimum(net,net2)
    dark = np.clip((-grain-.72)*3.3,0,1)
    micro = 3.0*large+3.35*mid+2.25*fine+2.5*cell+2.2*pores-2.5*dark
    redness = np.clip(red+.065*mid+.045*cell,0,1.35)
    common = micro-15*shade-29*folds+8*folds_edge-14*freckles+2*tendon
    common -= 46*fade(-.7,-2.65,x)
    base = (180,127,101) if back else (182,129,105)
    rgb = np.stack([base[0]+common+4*redness-18*veins,base[1]+common-18*redness-4*veins,
                    base[2]+common-11*redness+3*veins],2)
    # Sparse freckles have individual edges, sizes and locations.
    if back:
        for _ in range(134):
            i,j = rng.integers(14,x.shape[1]-14),rng.integers(14,x.shape[0]-14)
            sl = np.s_[j-11:j+12,i-11:i+12]
            dy,dx = np.mgrid[-11:12,-11:12]
            dab = bell(dx/rng.uniform(1.2,4.3))*bell(dy/rng.uniform(1,4.1))
            rgb[sl] -= (dab*rng.uniform(9,45))[...,None]*[.84,1,.86]
    # Height in texel units. Creases are shallow and also vary the roughness.
    height = .039*pores+.079*cell+.049*fine-.076*dark-.63*folds+.14*folds_edge+.17*veins
    rough = .58+.027*mid+.034*cell+.037*pores+.028*folds-.064*redness
    ao = 1-.058*folds-.074*shade
    return rgb,height,rough,ao


def surfaces(key,rng,u,v):
    if key in ('back','palm'):
        return skin(rng,u,v,key=='back')
    noise = rng.standard_normal(u.shape,dtype='f')
    cloud = field(rng,u,v,10,13)
    fine = field(rng,u,v,89,91)
    if key=='cloth':
        # Indigo cotton, diagonal 2:1 weave with a softer warp.
        a,b = (u*142+.19*cloud+.024*fine), (v*163+.071*cloud+.032*fine)
        warp = np.cos(6.283*a)
        weft = np.cos(6.283*b)
        twill = np.sin((a-b)*2.0944)
        lift = fade(-.84,.0,twill)
        yarn = lift*warp+(1-lift)*weft
        dye = cloud*3.3+fine*3+noise*3.1+5*yarn+3*twill
        rgb = np.stack([40+dye*.89,57+dye,72+dye*1.09],2)
        height = .16*yarn+.09*twill+.035*noise
        rough = .798+.04*noise-.051*yarn
    elif key=='nail':
        across = (v-.5)*2
        bed = fade(.17,.47,u)*fade(.995,.84,u)*bell(across/.9)
        moon = fade(.19,.13,u+.32*across**2+.01*fine)
        edge = fade(.913,.96,u+.08*across**2+.008*fine)
        ridges = field(rng,u,v,4,93)
        dye = 2*cloud+noise+1.8*ridges
        shade = dye-26*fade(.84,1.,across**2+(2*u-1)**4)
        rgb = np.stack([194+shade+14*bed+18*edge+9*moon,
                        143+shade+6*bed+46*edge+24*moon,
                        126+shade+10*bed+42*edge+24*moon],2)
        height = .028*ridges+.009*noise+.08*edge
        rough = .34+.028*cloud+.024*ridges+.053*edge
    else:
        if key=='button':
            horn = np.sin(u*39+v*20+1.8*cloud)
            mottled = (horn+.84*cloud+.28*fine)
            shade = mottled*9+noise*2
            rgb = np.stack([49+shade*1.4,38+shade,28+shade*.9],2)
            rough = .28+.024*noise+.04*mottled
        else:
            shade = 3*noise+4*cloud+2*fine
            base = [96,108,116] if key=='thread' else [19,25,33]
            rgb = np.stack([c+shade for c in base],2)
            rough = .755+.04*noise
        height = .027*fine+.012*noise
    return rgb,height,rough,np.ones_like(u)


def paint(out):
    rng = np.random.default_rng(20310)
    pictures = {key:np.zeros((SIZE,SIZE,3),np.uint8) for key in ['BaseColor','Normal','ORM']}
    for key,(i,j,w,h) in TILES.items():
        v,u = np.mgrid[:h,:w].astype('f')
        rgb,height,rough,ao = surfaces(key,rng,(u-8)/(w-16),(v-8)/(h-16))
        dy,dx = np.gradient(height)
        norm = np.stack([-dx,-dy,np.ones_like(dx)],2)
        norm /= np.linalg.norm(norm,axis=2)[...,None]
        orm = np.stack([ao,rough,np.zeros_like(ao)],2)
        for name,layer in zip(pictures,[rgb,(norm+1)*127.5,orm*255]):
            pictures[name][j:j+h,i:i+w] = np.rint(layer.clip(0,255)).astype('B')
    for name,layer in pictures.items():
        write_png(out/('T_FP10_'+name+'.png'),layer)
