"""Front elevations of the Yuva range, drawn to scale from the published dimensions.
Each piece is described in millimetres (x from the left, y up from the floor)."""
import json, math, re, sys

INK = '#F1ECE3'; WAL = '#D98A5F'; BG = 'none'


class Dr:
    def __init__(self, W, H, extra_left=0, extra_right=0, floor=True):
        self.W, self.H = W, H
        self.e = []; self.floor = floor
        self.xl, self.xr = extra_left, extra_right

    # primitives, in mm
    def R(s, x, y, w, h, rx=0, fill=None, stroke=WAL, sw=1.4, dash=None, op=1):
        s.e.append(('r', x, y, w, h, rx, fill, stroke, sw, dash, op))
    def C(s, cx, cy, r, fill=None, stroke=WAL, sw=1.4, dash=None, op=1):
        s.e.append(('c', cx, cy, r, fill, stroke, sw, dash, op))
    def E(s, cx, cy, rx, ry, fill=None, stroke=WAL, sw=1.4, op=1):
        s.e.append(('e', cx, cy, rx, ry, fill, stroke, sw, op))
    def L(s, pts, stroke=WAL, sw=1.4, dash=None, op=1, close=False, fill=None):
        s.e.append(('l', pts, stroke, sw, dash, op, close, fill))
    def hatch(s, x, y, w, h, step=34):
        # sisal: close diagonal lines clipped to the rectangle
        s.R(x, y, w, h, fill='rgba(217,138,95,.10)')
        t = -h
        while t < w:
            x1, y1 = x + max(t, 0), y + max(-t, 0)
            x2, y2 = x + min(t + h, w), y + min(w - t, h)
            if x2 > x1: s.L([(x1, y1), (x2, y2)], sw=.7, op=.7)
            t += step
    def slats(s, x, y, w, h, n):
        for i in range(1, n):
            s.L([(x + w * i / n, y), (x + w * i / n, y + h)], sw=.8, op=.75)
    def legs(s, x, w, h, inset=40, t=34):
        s.R(x + inset, 0, t, h); s.R(x + w - inset - t, 0, t, h)
    def bowl(s, cx, y, d):
        s.L([(cx - d / 2, y + d * .22), (cx - d * .36, y), (cx + d * .36, y), (cx + d / 2, y + d * .22), (cx - d / 2, y + d * .22)], stroke=INK, sw=1.1, op=.8)
    def ghost(s, x, y, w, h):
        s.R(x, y, w, h, stroke=INK, sw=.9, dash='4 5', op=.45)

    def svg(s, animal='cat', label=None, scale=None, w_label=None, h_label=None, vw=400, vh=300, wd=None, hd=None):
        wd = wd or (0, s.W); hd = hd or (0, s.H)
        gy = vh - 52; aw = 460 if animal == 'cat' else 760; ah = 300 if animal == 'cat' else 620
        total = s.xl + s.W + s.xr + 120 + aw
        k = scale or min((vw - 70) / total, (gy - 26) / max(s.H, ah))
        x0 = 44 + s.xl * k + ((vw - 70) - total * k) / 2
        X = lambda x: x0 + x * k; Y = lambda y: gy - y * k
        o = []
        if s.floor: o.append(f'<path d="M12 {gy}H{vw-12}" stroke="{INK}" stroke-opacity=".28"/>')
        for e in s.e:
            if e[0] == 'r':
                _, x, y, w, h, rx, fill, st, sw, dash, op = e
                o.append(f'<rect x="{X(x):.1f}" y="{Y(y+h):.1f}" width="{w*k:.1f}" height="{h*k:.1f}" rx="{rx*k:.1f}" fill="{fill or BG}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{op}"' if op != 1 else '') + '/>')
            elif e[0] == 'c':
                _, cx, cy, r, fill, st, sw, dash, op = e
                o.append(f'<circle cx="{X(cx):.1f}" cy="{Y(cy):.1f}" r="{r*k:.1f}" fill="{fill or BG}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{op}"' if op != 1 else '') + '/>')
            elif e[0] == 'e':
                _, cx, cy, rx, ry, fill, st, sw, op = e
                o.append(f'<ellipse cx="{X(cx):.1f}" cy="{Y(cy):.1f}" rx="{rx*k:.1f}" ry="{ry*k:.1f}" fill="{fill or BG}" stroke="{st}" stroke-width="{sw}"' + (f' opacity="{op}"' if op != 1 else '') + '/>')
            else:
                _, pts, st, sw, dash, op, close, fill = e
                d = 'M' + 'L'.join(f'{X(x):.1f} {Y(y):.1f}' for x, y in pts) + ('Z' if close else '')
                o.append(f'<path d="{d}" fill="{fill or "none"}" stroke="{st}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{op}"' if op != 1 else '') + '/>')
        npiece = len(o)
        T = lambda x, y, t, a='middle', op=.72, fs=11: f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{INK}" fill-opacity="{op}" font-size="{fs}" font-family="Jost,sans-serif">{t}</text>'
        # dimensions
        if w_label:
            o.append(f'<path d="M{X(wd[0]):.1f} {gy+12}H{X(wd[1]):.1f}M{X(wd[0]):.1f} {gy+8}v8M{X(wd[1]):.1f} {gy+8}v8" stroke="{INK}" stroke-opacity=".45" fill="none"/>')
            o.append(T((X(wd[0]) + X(wd[1])) / 2, gy + 30, w_label))
        if h_label:
            xx = X(-s.xl) - 12
            o.append(f'<path d="M{xx:.1f} {Y(hd[0]):.1f}V{Y(hd[1]):.1f}M{xx-4:.1f} {Y(hd[0]):.1f}h8M{xx-4:.1f} {Y(hd[1]):.1f}h8" stroke="{INK}" stroke-opacity=".45" fill="none"/>')
            o.append(f'<text x="{xx-7:.1f}" y="{(Y(hd[0])+Y(hd[1]))/2:.1f}" text-anchor="middle" fill="{INK}" fill-opacity=".72" font-size="11" font-family="Jost,sans-serif" transform="rotate(-90 {xx-7:.1f} {(Y(hd[0])+Y(hd[1]))/2:.1f})">{h_label}</text>')
        # the animal, to the same scale
        ax = X(s.W + s.xr + 120)
        if animal == 'cat':
            L, Hh = 460 * k, 250 * k
            o.append(f'<g fill="{INK}" opacity=".78"><ellipse cx="{ax+L*.42:.1f}" cy="{gy-Hh*.36:.1f}" rx="{L*.42:.1f}" ry="{Hh*.36:.1f}"/><circle cx="{ax+L*.86:.1f}" cy="{gy-Hh*.74:.1f}" r="{Hh*.24:.1f}"/><path d="M{ax+L*.74:.1f} {gy-Hh*.9:.1f}l{Hh*.06:.1f} {-Hh*.2:.1f}l{Hh*.12:.1f} {Hh*.14:.1f}zM{ax+L*.9:.1f} {gy-Hh*.94:.1f}l{Hh*.1:.1f} {-Hh*.18:.1f}l{Hh*.08:.1f} {Hh*.2:.1f}z"/><path d="M{ax+L*.02:.1f} {gy-Hh*.3:.1f}q{-L*.12:.1f} {-Hh*.5:.1f} {L*.04:.1f} {-Hh*.72:.1f}" fill="none" stroke="{INK}" stroke-width="{max(1.2,Hh*.09):.1f}" stroke-linecap="round"/></g>')
            o.append(T(ax + L * .45, gy + 30, 'cat', op=.5))
        else:
            L, Hh = 760 * k, 560 * k   # a medium dog, standing
            b = gy
            o.append(f'<g fill="{INK}" opacity=".78"><rect x="{ax+L*.12:.1f}" y="{b-Hh*.78:.1f}" width="{L*.62:.1f}" height="{Hh*.36:.1f}" rx="{Hh*.14:.1f}"/><rect x="{ax+L*.15:.1f}" y="{b-Hh*.5:.1f}" width="{L*.07:.1f}" height="{Hh*.5:.1f}" rx="{L*.03:.1f}"/><rect x="{ax+L*.27:.1f}" y="{b-Hh*.5:.1f}" width="{L*.07:.1f}" height="{Hh*.5:.1f}" rx="{L*.03:.1f}"/><rect x="{ax+L*.56:.1f}" y="{b-Hh*.5:.1f}" width="{L*.07:.1f}" height="{Hh*.5:.1f}" rx="{L*.03:.1f}"/><rect x="{ax+L*.66:.1f}" y="{b-Hh*.5:.1f}" width="{L*.07:.1f}" height="{Hh*.5:.1f}" rx="{L*.03:.1f}"/><path d="M{ax+L*.64:.1f} {b-Hh*.62:.1f}L{ax+L*.74:.1f} {b-Hh*1.0:.1f}L{ax+L*.98:.1f} {b-Hh*.9:.1f}L{ax+L*.97:.1f} {b-Hh*.78:.1f}L{ax+L*.8:.1f} {b-Hh*.74:.1f}L{ax+L*.74:.1f} {b-Hh*.5:.1f}Z"/><path d="M{ax+L*.76:.1f} {b-Hh*.98:.1f}l{-L*.03:.1f} {-Hh*.12:.1f}l{L*.08:.1f} {Hh*.08:.1f}z"/><path d="M{ax+L*.14:.1f} {b-Hh*.7:.1f}q{-L*.14:.1f} {-Hh*.06:.1f} {-L*.12:.1f} {-Hh*.3:.1f}" fill="none" stroke="{INK}" stroke-width="{max(1.2,Hh*.05):.1f}" stroke-linecap="round"/></g>')
            o.append(T(ax + L * .5, gy + 30, 'dog', op=.5))
        return ''.join(o[1:npiece] if s.floor else o[:npiece]), (o[0] if s.floor else '') + ''.join(o[npiece:]), round(k, 5), round(X(0), 1), gy, s.xl, s.W + s.xr


def door(d, x=0, w=820, h=2030):  # a dashed door for context
    d.ghost(x, 0, w, h); d.C(x + w - 90, 1000, 22, stroke=INK, sw=.9, op=.45)


P = {}
def piece(code, W, H, animal='cat', wl=None, hl=None, wd=None, hd=None, **kw):
    def deco(f):
        d = Dr(W, H, **kw); f(d); P[code] = (d, animal, wl if wl is not None else f'{W} mm', hl if hl is not None else f'{H}', wd, hd)
        return f
    return deco


@piece('C', 1160, 920)
def _(d):
    d.R(0, 0, 1160, 60); d.R(0, 60, 1160, 860, rx=14); d.L([(580, 60), (580, 920)], sw=.9)
    d.C(290, 470, 150); d.C(290, 470, 124, sw=.7, op=.6); d.L([(630, 520), (630, 620)], sw=2)

@piece('B', 800, 920, extra_left=640)
def _(d):
    d.R(0, 0, 800, 60); d.R(0, 60, 800, 860, rx=14); d.C(400, 450, 150); d.C(400, 450, 124, sw=.7, op=.6); d.R(-640, 0, 600, 14, stroke=INK, sw=.8, op=.5)

@piece('T1', 1170, 1160, wl='1170 mm base')
def _(d):
    d.R(0, 0, 1170, 40)
    for i, n in enumerate((1, 2, 3)):
        x = 120 + i * 310
        for j in range(n):
            d.R(x, 40 + j * 360, 310, 360, rx=10)
            if j == n - 1: d.C(x + 155, 40 + j * 360 + 180, 100)
            else: d.L([(x + 155, 40 + j * 360 + 30), (x + 155, 40 + j * 360 + 330)], sw=.7, op=.6)
    d.hatch(1050, 40, 90, 1080, step=26)

@piece('F1', 780, 540)
def _(d):
    d.R(0, 0, 780, 540, rx=45); d.L([(34, 330), (746, 330)], sw=.9); d.L([(34, 160), (746, 160)], sw=.9)
    d.bowl(250, 50, 180); d.bowl(530, 50, 180); d.L([(340, 430), (440, 430)], sw=2)

@piece('D1', 920, 740, animal='dog')
def _(d):
    d.R(0, 0, 920, 740, rx=30); d.R(90, 60, 460, 600, rx=18, sw=.9)
    for r in range(6):
        for c in range(4):
            d.C(630 + c * 66 + (33 if r % 2 else 0), 110 + r * 100, 15, sw=.8)

@piece('D2', 1000, 580, animal='dog', hl='580')
def _(d):
    for x in (0, 950): d.R(x, 0, 50, 520)
    d.R(0, 440, 1000, 50); d.R(50, 490, 900, 90, rx=30, stroke=INK, sw=1, op=.7); d.R(50, 330, 900, 110, sw=.8, op=.6)
    d.R(1040, 0, 600, 145); d.R(1040, 145, 300, 145)

@piece('D3', 1050, 232, animal='dog')
def _(d):
    d.R(0, 0, 1050, 90); d.R(30, 90, 990, 142, rx=50, stroke=INK, sw=1, op=.75)
    for x in (230, 820): d.L([(x, 0), (x, 232)], sw=2.2)

@piece('D4', 2000, 500, animal='dog')
def _(d):
    d.R(60, 0, 1880, 80, sw=.9, op=.7); d.R(0, 80, 2000, 60); d.R(20, 140, 1960, 180, rx=40, stroke=INK, sw=1, op=.75)
    d.R(20, 320, 1960, 180, rx=90, stroke=INK, sw=1, op=.6)

@piece('K1', 644, 420, wl='Ø644 mm')
def _(d):
    d.R(0, 0, 644, 30); d.R(22, 30, 600, 360, rx=20, fill='rgba(241,236,227,.06)', stroke=INK, sw=1, op=.8); d.R(0, 390, 644, 30)
    for x in (60, 322, 584): d.L([(x, 30), (x, 390)], sw=1)
    d.C(200, 200, 100)

@piece('D5', 1242, 560, animal='dog', wl='1360 mm ramp', hl='560')
def _(d):
    d.L([(0, 0), (1242, 560), (1242, 505), (124, 0)], close=True, fill='rgba(217,138,95,.10)')
    for i in range(1, 12): d.L([(i * 100, i * 45 + 8), (i * 100 + 30, i * 45 + 22)], sw=.8, op=.7)
    d.ghost(1242, 0, 700, 560)

@piece('D6', 1950, 650, animal='dog', wl='3 × 650 mm panels', hl='')
def _(d):
    for i in range(3):
        x = i * 650; d.R(x + 20, 40, 610, 560); d.slats(x + 20, 40, 610, 560, 14)
    for i in range(4): d.R(i * 650 - 14, 0, 28, 650)

@piece('K2', 944, 140, wl='Ø944 mm')
def _(d):
    d.R(0, 0, 944, 70, rx=30); d.L([(60, 70), (200, 140), (744, 140), (884, 70)], stroke=INK, sw=1, op=.75)

@piece('K3', 320, 620, wl='arm 180–320 mm', hl='500 drop', hd=(90, 590), extra_left=60)
def _(d):
    d.ghost(0, 0, 320, 590); d.ghost(320, 0, 760, 420)
    d.hatch(-34, 90, 34, 500, step=22); d.hatch(320, 190, 34, 400, step=22); d.R(-34, 590, 388, 30, rx=10)

@piece('K4', 520, 2500, wl='', hl='2300–2800')
def _(d):
    d.L([(-300, 2500), (820, 2500)], stroke=INK, sw=1, op=.35); d.R(240, 0, 40, 2500); d.R(200, 2470, 120, 30); d.R(180, 0, 160, 24)
    for y, s in ((700, -1), (1250, 1), (1800, -1)):
        d.R(260 + (20 if s > 0 else -280), y, 260, 30, rx=10); d.R(232, y - 30, 56, 60, sw=.9)

@piece('K5', 1500, 1500, wl='440 mm', hl='', wd=(0, 440))
def _(d):
    for i in range(4):
        x, y = i * 350, 380 + i * 330; d.R(x, y, 440, 36)
        d.L([(x + 60, y + 36), (x + 60, y + 240)], sw=.9, op=.7); d.L([(x + 380, y + 36), (x + 380, y + 240)], sw=.9, op=.7)

@piece('K6', 1460, 2180, wl='1460 mm', hl='')
def _(d):
    door(d, 320); d.R(0, 2100, 1460, 50); d.R(40, 2150, 1380, 14, stroke=INK, sw=.8, op=.6)
    d.E(1300, 1650, 170, 24); d.E(1420, 1250, 170, 24)

@piece('K7', 1200, 1040, wl='Ø494 mm', hl='', wd=(690, 1184))
def _(d):
    d.R(0, 700, 1200, 40, stroke=INK, sw=1, op=.5); d.ghost(60, 0, 50, 700); d.ghost(1090, 0, 50, 700)
    d.R(900, 660, 70, 120); d.L([(935, 780), (935, 940)], sw=2); d.R(690, 940, 494, 34, rx=14); d.R(710, 974, 454, 40, rx=18, stroke=INK, sw=1, op=.7)

@piece('K8', 960, 1300, wl='960 mm', hl='', extra_left=520)
def _(d):
    d.R(0, 1000, 960, 44, rx=22); d.bowl(300, 1044, 200); d.bowl(660, 1044, 200); d.R(-340, 640, 300, 64, rx=10); d.R(-520, 300, 300, 64, rx=10)

@piece('F2', 800, 215, wl='Ø340 mm', wd=(0, 340))
def _(d):
    for x in (0, 460):
        d.R(x, 153, 340, 62, rx=14); d.L([(x + 70, 153), (x + 20, 0)]); d.L([(x + 270, 153), (x + 320, 0)]); d.L([(x + 170, 153), (x + 170, 0)], sw=.9, op=.7); d.bowl(x + 170, 215, 220)

@piece('F3', 640, 96)
def _(d):
    d.R(0, 56, 640, 40); d.R(0, 0, 40, 56); d.R(600, 0, 40, 56); d.bowl(190, 96, 220); d.bowl(450, 96, 220)

@piece('D7', 1620, 818, animal='dog')
def _(d):
    for x in (0, 820):
        d.R(x, 60, 800, 758); d.slats(x, 60, 800, 758, 16)
    for x in (120, 1380): d.R(x, 0, 120, 60)

@piece('K9', 520, 1500, wl='420 mm', hl='1150', wd=(50, 470), hd=(300, 1450))
def _(d):
    d.hatch(50, 300, 420, 1150, step=30); d.R(0, 1450, 520, 40)

@piece('D8', 1900, 820, animal='dog')
def _(d):
    d.R(0, 0, 1900, 820, rx=12); d.L([(950, 0), (950, 820)], sw=.9)
    for x in (475, 1425): d.L([(x, 0), (x, 820)], sw=.7, op=.6)
    d.R(60, 0, 830, 110, rx=40, stroke=INK, sw=1, op=.7); d.R(40, 110, 870, 660, dash='5 5', sw=.9)

@piece('K10', 500, 904, wl='Ø500 mm base')
def _(d):
    d.R(0, 0, 500, 40, rx=10); d.hatch(175, 40, 150, 824, step=24); d.R(140, 864, 220, 40, rx=14)

@piece('K11', 460, 1300, wl='2 × 230 mm', hl='1036', hd=(120, 1156))
def _(d):
    d.L([(230, 0), (230, 1300)], stroke=INK, sw=1, op=.4); d.hatch(0, 120, 230, 1036, step=26); d.hatch(230, 120, 230, 1036, step=26)

@piece('K12', 430, 620, wl='150 + 280 mm', hl='500', hd=(60, 560), extra_left=500)
def _(d):
    d.ghost(-500, 0, 930, 620); d.L([(150, 0), (150, 620)], stroke=INK, sw=1, op=.4); d.hatch(0, 60, 150, 500, step=22); d.hatch(150, 60, 280, 500, step=22)

@piece('K13', 820, 2030, wl='330 mm', hl='1150', wd=(245, 575), hd=(420, 1570))
def _(d):
    door(d); d.hatch(245, 420, 330, 1150, step=28)
    for x in (300, 520): d.L([(x, 1570), (x, 2030)], sw=1.6)

@piece('K14', 1300, 1400, wl='340 mm', hl='', wd=(0, 340))
def _(d):
    for i in range(4): d.R(i * 320, 300 + i * 320, 340, 43, rx=8)

@piece('F4', 700, 90, wl='Ø300 mm', wd=(0, 300))
def _(d):
    for x in (0, 400):
        d.R(x, 0, 300, 90, rx=16); d.bowl(x + 150, 90, 240)
        for i in range(1, 6): d.L([(x + i * 50, 8), (x + i * 50, 82)], sw=.6, op=.5)

@piece('F5', 600, 36)
def _(d):
    d.R(0, 0, 600, 36, rx=10); d.bowl(160, 36, 264); d.bowl(440, 36, 264)

@piece('P1', 820, 2030, wl='370 mm', hl='456', wd=(225, 595), hd=(60, 516))
def _(d):
    door(d); d.R(225, 60, 370, 456, rx=24); d.R(265, 100, 290, 376, rx=14, fill='rgba(241,236,227,.08)', stroke=INK, sw=1, op=.8)

@piece('F6', 440, 964)
def _(d):
    d.R(0, 0, 440, 964, rx=16); d.R(110, 420, 220, 420, rx=10, stroke=INK, sw=1, op=.6); d.L([(110, 560), (330, 560)], stroke=INK, sw=.7, op=.5)
    d.R(40, 60, 360, 190, rx=10, sw=.9); d.bowl(220, 80, 240)

@piece('K15', 560, 1595)
def _(d):
    d.R(0, 0, 40, 1595); d.R(520, 0, 40, 1595); d.hatch(40, 120, 480, 980, step=30); d.R(-40, 1160, 640, 34, rx=10); d.R(0, 1560, 560, 35)

@piece('K16', 532, 604)
def _(d):
    d.R(40, 0, 30, 90); d.R(462, 0, 30, 90); d.R(0, 90, 532, 514, rx=12); d.L([(0, 460), (532, 460)], sw=.9); d.L([(216, 530), (316, 530)], sw=2)
    d.C(266, 270, 120); d.C(266, 270, 136, sw=.8, op=.6)

@piece('D9', 1300, 760, animal='dog')
def _(d):
    d.R(0, 720, 1300, 40); d.legs(0, 1300, 720, inset=20, t=40); d.R(40, 110, 1220, 34); d.R(60, 144, 1180, 100, rx=44, stroke=INK, sw=1, op=.75); d.R(60, 560, 1180, 30, sw=.8, op=.6)

@piece('K17', 720, 1500, wl='640 mm', hl='', wd=(0, 640), extra_left=180)
def _(d):
    d.ghost(-80, 940, 800, 560); d.L([(-180, 900), (820, 900)], stroke=INK, sw=1, op=.5); d.R(0, 860, 640, 30, rx=8); d.R(20, 890, 600, 44, rx=20, stroke=INK, sw=1, op=.7)
    d.L([(320, 860), (300, 700), (320, 600)], sw=1.6)

@piece('D10', 1150, 300, animal='dog')
def _(d):
    d.R(0, 0, 1150, 100, rx=14); d.R(60, 100, 1030, 90, rx=40, stroke=INK, sw=1, op=.75); d.C(85, 215, 85, stroke=INK, sw=1, op=.75); d.C(1065, 215, 85, stroke=INK, sw=1, op=.75)
    d.R(85, 190, 980, 110, rx=55, stroke=INK, sw=1, op=.5)

@piece('D11', 1300, 566, animal='dog')
def _(d):
    for x in (40, 1220): d.L([(x, 0), (x + 20, 180), (x + 40, 0)], close=True)
    d.R(0, 180, 1300, 70); d.R(40, 250, 1220, 110, rx=40, stroke=INK, sw=1, op=.75)
    d.L([(0, 250), (0, 500), (60, 566), (1240, 566), (1300, 500), (1300, 250)])
    d.L([(140, 360), (140, 566)], sw=.7, op=.5); d.L([(1160, 360), (1160, 566)], sw=.7, op=.5)

@piece('D12', 1200, 380, animal='dog', hl='160 / 380')
def _(d):
    d.R(0, 0, 1200, 70); d.R(30, 70, 1140, 90, rx=30, stroke=INK, sw=1, op=.75)
    for i in range(1, 9): d.L([(30 + i * 126, 76), (30 + i * 126, 154)], stroke=INK, sw=.6, op=.4)
    d.R(40, 160, 1120, 220, rx=110, stroke=INK, sw=1, op=.6)

@piece('K18', 580, 560, wl='Ø580 mm')
def _(d):
    d.R(0, 0, 580, 560, rx=24); d.E(290, 250, 170, 170); d.E(290, 250, 140, 140, sw=.7, op=.6)
    for i in range(1, 8): d.L([(i * 72.5, 480), (i * 72.5, 552)], sw=.6, op=.5)

@piece('D13', 1600, 644, animal='dog')
def _(d):
    d.legs(0, 1600, 120, inset=60, t=36); d.R(0, 120, 1600, 524, rx=12); d.L([(640, 120), (640, 644)], sw=.9); d.L([(1120, 150), (1120, 614)], sw=.9)
    d.R(50, 160, 540, 440, rx=30, fill='rgba(241,236,227,.05)'); d.R(80, 160, 480, 90, rx=40, stroke=INK, sw=1, op=.7)
    for x in (670, 1130):
        d.R(x, 150, 440, 464, sw=.9); d.slats(x, 150, 440, 464, 22)

@piece('E1', 1000, 1900, wl='1000 mm', hl='')
def _(d):
    d.R(0, 1480, 1000, 280, rx=12)
    for x in (180, 420, 660): d.C(x, 1640, 26, fill=WAL)
    d.R(760, 1500, 200, 180, rx=14, stroke=INK, sw=1, op=.7); d.L([(180, 1640), (150, 1100), (210, 1100), (180, 1640)], stroke=INK, sw=1, op=.5)

@piece('P2', 1030, 2030, wl='150 mm', hl='', wd=(60, 210))
def _(d):
    d.ghost(0, 0, 60, 2030); d.R(210, 0, 820, 2030, stroke=INK, sw=.9, dash='4 5', op=.45); d.L([(60, 1000), (210, 1000)], sw=3); d.C(60, 1000, 16, fill=WAL); d.C(210, 1000, 16, fill=WAL)

@piece('A', 1100, 580)
def _(d):
    d.R(0, 0, 1100, 50); d.R(0, 50, 1100, 530, rx=12); d.L([(560, 50), (560, 580)], sw=.9); d.C(260, 300, 140); d.L([(610, 280), (610, 360)], sw=2)


if __name__ == '__main__':
    out = {}
    for c, (d, animal, wl, hl, wd, hd) in P.items():
        out[c] = list(d.svg(animal, w_label=wl or None, h_label=hl or None, wd=wd, hd=hd))
    open(sys.argv[1], 'w').write('window.YG=' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';')
    print(len(out), 'pieces', sum(len(v[0])+len(v[1]) for v in out.values()) // 1024, 'KB')
