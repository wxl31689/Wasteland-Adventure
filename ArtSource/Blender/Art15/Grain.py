"""Cycles and UE: tileable, substrate-specific relief. RG encode signed gradients, B encodes patina."""
import bpy as b,numpy as np,json,hashlib,sys
from pathlib import Path
folder=Path(sys.argv[-1])
folder.mkdir(exist_ok=False,parents=True)
N=2048
y,x=np.mgrid[:N,:N].astype('f')/N
rng=np.random.default_rng(611207)
def field(nx,ny):
    taps=rng.standard_normal((ny,nx),dtype='f')
    u,v=x*nx,y*ny
    i,j=u.astype('i'),v.astype('i')
    a,c=(u-i).astype('f'),(v-j).astype('f')
    a*=a*(3-2*a)
    c*=c*(3-2*c)
    return (taps[j,i]*(1-a)+taps[j,(i+1)%nx]*a)*(1-c)+(taps[(j+1)%ny,i]*(1-a)+taps[(j+1)%ny,(i+1)%nx]*a)*c
def wave(t):return np.sin(t*np.float32(2*np.pi))
def sat(t):return np.clip(t,0.,1.)
def save(name,h,r,cm):
    # Central differences of measured height in millimetres, including the wrap boundary.
    p=folder/('T_CH15_'+name+'.png')
    buf=np.ones((N,N,4),'f')
    for i in [0,1]:
        diff=(np.roll(h,1,1-i)-np.roll(h,-1,1-i))*N/(cm*20.)
        buf[:,:,i]=sat(.5+diff*.65)[::-1]
    buf[:,:,2]=sat(.5+r)[::-1]
    img=b.data.images.new(p.stem,N,N,alpha=False,float_buffer=False,is_data=True)
    img.pixels.foreach_set(buf.ravel())
    img.filepath_raw=str(p)
    img.file_format='PNG'
    img.save()
    b.data.images.remove(img)
    index[name]=dict(cm=cm,sha=hashlib.sha256(p.read_bytes()).hexdigest(),sigma=float(h.std()))
    print('ART15',name,flush=True)
index={}
fine=field(976,976)
dust=field(348,348)
cloud=field(9,9)
pores=sat((fine-1.36)*1.8)
salt=sat((field(78,84)+.35*dust-1.)*2)
save('Chalk',.044*fine+.065*dust-.145*pores-.21*salt+.08*field(27,27),.096*cloud+.115*dust+.22*salt,56)
chip=sat((field(53,77)+.24*dust-.82)*3.1)
vein=sat((abs(field(19,32))-.98)*6.)
save('Aggregate',.035*fine+.034*dust-.096*chip+.054*vein,.16*chip-.16*vein+.07*dust+.043*cloud,54)
brush=field(36,957)
scratch=sat((field(13,990)+.4*cloud-1.76)*3)
oxide=sat((field(55,86)+.5*cloud+.48*dust-.94)*1.84)
save('Enamel',.012*brush-.038*scratch-.071*oxide-.05*pores,.055*brush+.14*scratch+.24*oxide+.072*cloud,44)
fiber=field(23,954)
grain=y+.008*wave(x*2+wave(3*y))+.005*field(4,11)
ring=wave(57*grain+.34*wave(grain*19))
save('Grain',.031*fiber+.044*ring-.084*sat((fiber-1.14)*2),.082*ring+.086*fiber+.069*cloud,53)
warp=wave(x*261+.033*field(37,9))
weft=wave(y*261+.029*field(9,37))
lock=wave(x*87)*wave(y*87)
knit=(warp+weft+lock*(warp-weft))*.45
save('Twill',.074*knit+.018*fine+.052*field(14,26),.15*knit+.057*dust+.05*cloud,39)
ridge=x+.009*field(23,7)+wave(y*3+x*2)*.008
fissure=sat((wave(51*ridge)+.29*field(17,13)-.42)*2)
save('Rind',.059*fine+.065*dust+.19*field(66,13)-.49*fissure,.18*fissure+.087*dust+.064*cloud,78)
(folder/'Tiles.json').write_text(json.dumps(index,indent=1))
