#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint - make.fun program/v1 entry.
Draws one wordless 1024x1024 PNG to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png locally) with a pure
stdlib rasteriser at 2x supersampling, downsampled for smooth edges.
No network, and no text or lettering anywhere in the picture."""

import math, os, struct, zlib
S = 2; W = H = 1024
buf = bytearray(W * S * H * S * 3)
def put(x, y, c):
    if 0 <= x < W * S and 0 <= y < H * S:
        i = (y * W * S + x) * 3; buf[i:i+3] = bytes(c)
def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0*S)), min(W*S, int(x1*S))
    if x1 <= x0: return
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, int(y0*S)), min(H*S, int(y1*S))):
        a = (y * W * S + x0) * 3; buf[a:a+len(row)] = row
def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
        t = (yy/S - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t*t)
        rect(cx-dx, yy/S, cx+dx, yy/S + 1/S, c)
def circle(cx, cy, r, c): ellipse(cx, cy, r, r, c)
def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        y = yy / S; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]): rect(a, y, b, y + 1/S, c)
def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
    for i in range(n+1):
        t = i / n; circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, c)
def paw(x, y, s, c, ang=0):
    ellipse(x, y, 16*s, 13*s, c)
    for dx, dy in ((-20,-16),(-7,-24),(7,-24),(20,-16)):
        ca, sa = math.cos(ang), math.sin(ang)
        ellipse(x+(dx*ca-dy*sa)*s, y+(dx*sa+dy*ca)*s, 7*s, 9*s, c)
def heart(cx, cy, s, c):
    circle(cx-14*s, cy-8*s, 16*s, c); circle(cx+14*s, cy-8*s, 16*s, c)
    poly([(cx-28*s, cy-2*s), (cx+28*s, cy-2*s), (cx, cy+34*s)], c)
def save():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"); os.makedirs(out, exist_ok=True)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y*S+dy) * W * S + x*S) * 3
                for dx in range(S):
                    i = base + dx*3
                    acc[0] += buf[i]; acc[1] += buf[i+1]; acc[2] += buf[i+2]
            raw += bytes(v // (S*S) for v in acc)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))
    p = os.path.join(out, "entry.png"); tmp = p + ".tmp"
    with open(tmp, "wb") as f: f.write(png)
    os.chmod(tmp, 0o644); os.replace(tmp, p)
    print(f"wrote {p} ({len(png)} bytes, {W}x{H})")


# cafe: warm wall, window, shelf with cups, counter
rect(0,0,1024,1024,(246,225,196)); rect(0,700,1024,1024,(150,96,58))
for x in range(0,1024,128): rect(x,700,x+6,1024,(128,79,46))
rect(60,70,360,420,(190,220,228)); rect(60,70,360,92,(120,80,52)); rect(60,398,360,420,(120,80,52))
rect(196,70,218,420,(120,80,52)); circle(290,150,42,(250,214,110))
rect(640,90,960,300,(84,64,54))
for i,c in enumerate([(220,90,80),(240,180,90),(120,180,160)]):
    rect(680+i*95,205,745+i*95,255,c); ellipse(712+i*95,205,33,9,(255,244,224))
rect(640,262,960,282,(120,80,52))
# body + apron
ellipse(470,760,230,240,(222,150,82)); poly([(360,560),(580,560),(640,980),(300,980)],(70,110,120))
rect(360,560,580,600,(56,90,100)); line(400,560,430,470,16,(56,90,100)); line(540,560,510,470,16,(56,90,100))
heart(470,760,1.4,(245,240,225))
# head: ears, face, cream muzzle, focused eyes, nose
poly([(300,330),(340,150),(450,270)],(200,120,60)); poly([(640,330),(600,150),(490,270)],(200,120,60))
poly([(330,300),(352,205),(415,275)],(245,190,150)); poly([(610,300),(588,205),(525,275)],(245,190,150))
ellipse(470,390,205,185,(232,160,90)); ellipse(470,475,125,88,(252,238,214))
ellipse(395,470,62,55,(252,238,214)); ellipse(545,470,62,55,(252,238,214))
circle(392,385,17,(40,30,26)); circle(548,385,17,(40,30,26))
circle(398,378,6,(255,255,255)); circle(554,378,6,(255,255,255))
line(350,335,430,352,13,(150,90,45)); line(590,335,510,352,13,(150,90,45))
ellipse(470,452,30,21,(45,32,30)); line(470,473,470,492,7,(120,80,60))
for i in range(3): line(430+i*8,505+i*2,510-i*8,505+i*2,5,(190,130,90))
circle(330,455,30,(244,165,140)); circle(610,455,30,(244,165,140))
# raised paw holding pitcher, pouring into cup on counter
line(600,640,760,560,72,(222,150,82)); circle(768,556,46,(252,238,214))
poly([(735,470),(855,470),(838,590),(752,590)],(180,190,198)); ellipse(795,470,60,14,(210,218,224))
line(838,500,900,545,15,(150,160,168)); poly([(742,478),(700,520),(748,540)],(150,160,168))
line(712,532,742,700,10,(252,246,232)); line(724,532,748,700,6,(240,224,196))
ellipse(760,770,118,26,(240,240,238)); poly([(665,705),(855,705),(825,800),(695,800)],(250,250,248))
ellipse(760,708,95,20,(150,92,52)); heart(760,700,0.85,(252,246,232))
line(852,725,905,745,16,(250,250,248)); line(905,745,850,775,16,(250,250,248))
for dx in (-52,52):
    for i in range(10): circle(760+dx+12*math.sin(i/2.2),655-i*12,5,(255,255,255))
paw(300,830,1.1,(252,238,214))
save()

