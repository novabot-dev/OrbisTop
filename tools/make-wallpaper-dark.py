#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Draw OrbisTop's dark desktop wallpapers: a charcoal-to-navy gradient with a faint
geometric grid and a soft vignette, deterministic (no external artwork or downloads).

Output: out/wallpaper-dark/orbis-dark-720.bmp (1280x720) and
out/wallpaper-dark/orbis-dark-1080.bmp (1920x1080), uncompressed 24-bit bottom-up BMP,
as ps5drv's WINE_PS5_WALLPAPER layer and Wine's LoadImage read them, plus manifest.json.
"""
import hashlib,json,math,pathlib,struct
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'out/wallpaper-dark'
SIZES=(('orbis-dark-720.bmp',1280,720),('orbis-dark-1080.bmp',1920,1080))

def mix(a,b,t):
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t)

def bmp(width,height,rows):
    image=b''.join(rows[::-1])  # bottom-up
    return (b'BM'+struct.pack('<IHHI',54+len(image),0,0,54)+
            struct.pack('<IiiHHIIiiII',40,width,height,1,24,0,len(image),2835,2835,0,0)+image)

def pixel(c):
    return bytes(max(0,min(255,int(v+0.5))) for v in (c[2],c[1],c[0]))

def draw(width,height,cell):
    # top charcoal to deep slate blue at the bottom; subtle blue accent near the centre
    top=(16,18,24);bottom=(26,31,41)
    grid_minor=(38,46,60);grid_major=(48,58,76)
    rows=[]
    for y in range(height):
        ty=y/(height-1)
        base=mix(top,bottom,ty)
        row=bytearray()
        dy=(y/(height-1)-0.46)*1.9
        for x in range(width):
            c=base
            dx=(x/(width-1)-0.5)*2.0
            # faint central lift, soft corner vignette
            c=mix(c,(30,40,58),0.22*math.exp(-(dx*dx+dy*dy)*1.6))
            vign=min(1.0,(dx*dx*0.55+dy*dy*0.65))
            c=mix(c,(10,12,16),0.42*vign)
            # hairline grid; every fifth line is slightly stronger
            gx=x%cell;gy=y%cell
            if gx==0 or gy==0:
                major=(x//cell)%5==0 if gx==0 else (y//cell)%5==0
                c=mix(c,grid_major if major else grid_minor,0.45 if major else 0.22)
            # ordered dither to keep the gradient smooth in 24-bit
            d=((x&1)^((y&1)<<1))-1.5
            row+=pixel((c[0]+d,c[1]+d,c[2]+d))
        rows.append(bytes(row))
    return bmp(width,height,rows)

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True);items=[]
    for name,width,height in SIZES:
        cell=40 if width<=1280 else 60
        data=draw(width,height,cell)
        (OUT/name).write_bytes(data)
        items.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),
                      'width':width,'height':height,'bpp':24})
        print(name,width,height,items[-1]['sha256'],flush=True)
    (OUT/'manifest.json').write_text(json.dumps({'generator':'tools/make-wallpaper-dark.py','wallpapers':items},indent=2)+'\n')
