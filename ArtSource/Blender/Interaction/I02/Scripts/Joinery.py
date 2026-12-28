"""Blender/NumPy PBR atlas. RGB base colour, DX tangent normals and linear ORM."""
from pathlib import Path
import struct
import zlib
import numpy as np

SIZE = 2048
TILES = [(0, 0, 1024, 2048)] + [(1024 + 512*(i % 2), 512*(i//2), 512, 512) for i in range(8)]


def png(file, pixels):
    def chunk(name, data):
        return struct.pack('>I', len(data))+name+data+struct.pack('>I', zlib.crc32(name+data))
    header = struct.pack('>IIBBBBB', SIZE, SIZE, 8, 2, 0, 0, 0)
    raw = b''.join(b'\0'+row.tobytes() for row in pixels)
    file.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', header)+chunk(b'IDAT', zlib.compress(raw, 7))+chunk(b'IEND', b''))


def paint(out):
    out.mkdir()
    rng = np.random.default_rng(241118)
    images = [np.empty((SIZE, SIZE, 3), np.uint8) for _ in range(3)]
    for slot, (u, v, w, h) in enumerate(TILES):
        yy, xx = np.mgrid[:h, :w].astype('f')
        x, y = xx/w, yy/h

        def field(c, r):
            a = rng.normal(size=(r+1, c+1)).astype('f')
            def indices(t, count):
                p = t*count
                i = p.astype('i')
                q = p-i
                return i, (q*q*(3-2*q)).astype('f')
            i, m = indices(x, c)
            j, n = indices(y, r)
            return (1-n)*(a[j,i]*(1-m)+a[j,i+1]*m)+n*(a[j+1,i]*(1-m)+a[j+1,i+1]*m)

        dust = rng.normal(size=(h, w)).astype('f')
        broad = field(6, 9)
        stain = field(30, 36)
        pits = field(130, 130)
        metal = 0.
        if slot in (0, 1):
            # Flow around knots and cut annual rings in the long direction of each board.
            bend = x+.007*field(6, 8)+.011*np.sin(12*y+4*x)+.003*field(21, 10)
            knot = np.zeros_like(x)
            for cx, cy in [(.26, .31), (.714, .72), (.864, .136), (.43, .927)]:
                dx = x-cx
                d = np.sqrt(dx*dx+((y-cy)*1.36)**2+.00001)
                bend += .025*np.sign(dx)*np.exp(-16*d)
                knot += np.exp(-70*d)*(.63+.34*np.cos(d*830))
            radius = np.sqrt((bend-.445)**2 + (.07+.08*np.cos(6.5*y))**2)
            grain = np.cos((radius*69 + field(12, 8)*.069)*np.pi*2)
            fibre = field(318, 13)
            pore = np.maximum(0, field(628, 96)-1.03)
            tone = 1+.089*broad+.045*grain+.035*fibre+.025*stain+.022*dust-.094*pore-.67*knot
            tint = (111, 62, 36) if slot == 0 else (150, 91, 47)
            rough = .405+.035*broad+.027*stain+.059*pore
            height = .067*fibre+.03*grain-.13*pore+.014*dust
        elif slot in (2, 3):
            tint = (207, 153, 78) if slot == 2 else (108, 70, 34)
            patina = np.minimum(.85, np.maximum(0, .25*broad+.13*stain+.061*pits-.18))
            metal = .94-patina*.54
            scuff = np.maximum(0, field(71, 446)-1.32)
            tone = .97+.022*dust+.011*scuff+.025*stain-.52*patina
            rough = (.295 if slot == 2 else .41)+patina*.4+.043*stain+.03*scuff
            height = .021*dust+.06*patina+.03*scuff
        elif slot == 4:
            tint = (38, 29, 25)
            tone = 1+.114*broad+.037*stain+.039*dust
            rough = .29+.05*stain
            height = .017*dust
        elif slot == 5:
            tint = (116, 145, 137)
            rib = np.sin(2*np.pi*xx/23)
            tone = .89+.073*stain+.07*broad+.092*rib-.062*field(200, 4)
            rough = .34+.025*stain
            height = rib*1.83+.068*pits
        else:
            tint = [(49, 76, 67), (161, 156, 133), (75, 77, 71)][slot-6]
            tone = .99+.038*broad+.023*stain+.019*pits+.015*dust
            rough = (.44 if slot == 6 else .71)+.031*stain
            height = .051*pits+.056*stain+.028*dust
            if slot == 8:
                edge = np.minimum(xx % 128, yy % 128)
                line = np.clip(1.8-edge, 0, 1)
                tone -= .51*line
                height -= .51*line
        rgb = tone[:,:,None]*np.array(tint, dtype='f')
        if slot in (2, 3):
            rgb += patina[:,:,None]*np.array([-84, 1, 38])
        dv, du = np.gradient(height)
        normal = np.stack((-du, -dv, np.ones_like(du)), -1)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        orm = np.stack((np.clip(1+height*.08, .75, 1), np.clip(rough, .19, .92), np.full_like(tone,metal)), -1)
        for dst, src in zip(images, (rgb, 127.5+127.5*normal, 255*orm)):
            dst[v:v+h, u:u+w] = np.clip(np.rint(src), 0, 255).astype('u1')
    for key, img in zip(('Wood', 'Normal', 'ORM'), images):
        png(out/('T_I02_'+key+'.png'), img)
