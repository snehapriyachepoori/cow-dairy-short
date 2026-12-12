"""post_modern.py — High-Level Modern 2D/2.5D Motion Graphics, Glassmorphism HUD & Animated Charts.

Composites studio-grade 2D motion graphics over rendered 3D bru3D frames (supports any resolution,
auto-scales cleanly from 720x1280 preview to native 1440x2560 @ 60 fps final):
  - Top-Left Glassmorphism PROFIT METER ($) with animated green/red bar + delta arrow
  - Top-Right Glassmorphism TRICKS N/10 counter pill
  - Beat-synced Modern 2D Animated Data Charts & Inserts:
      * 0.0-2.8s:   VHS Rewind / Alert Flash + Comic Skid Accent + Hook Caption
      * 14.5-19.5s: 2% Floor Slope Graphic Card
      * 24.0-30.5s: RED X + VHS ◀◀ REWIND Scanlines + Boot-Tread Comparison Pill
      * 38.0-43.5s: Animated 24-Hour Lying Ring (12h/day blue arc)
      * 45.5-51.0s: Animated 2D Bar Chart (MATTRESS 2x LAME vs SAND 1x) + VHS Rewind
      * 58.0-67.0s: 70°F + HUMID Heat Alert Card & E↔W Barn Spin Compass Pill
      * 78.0-86.5s: TMR Mixer 3-Ingredient Pill (HAY · CORN · GRAIN)
      * 94.0-101s:  Bunker Silo 30-Day Fermentation & Sauerkraut Badge
      * 102-111s:   12/200 Hand-Milking Counter -> 60/MIN Pulsation Pulse Pill
      * 114-127s:   100°F Bacteria Alert -> GRADE A Legal Stamp (≤45°F in 2H) -> 38°F ✓
      * 128-139s:   21-Day Heat Calendar Strip + Live Activity Spike Graph
      * 141-144.5s: 15 TONS/DAY -> WASTE SHATTER -> Circular Economy Loop + MAX PROFIT!
  - Bold lowercase kinetic captions in lower third (y=0.78) with thick dark outline
"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import timeline as TL

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(ROOT, 'assets', 'Poppins-Bold.ttf')


def _font(size):
    try:
        return ImageFont.truetype(FONT_PATH, int(size))
    except Exception:
        return ImageFont.load_default()


def _spring(u):
    """Snappy Motion-4 style anticipation -> overshoot -> settle curve."""
    u = max(0.0, min(1.0, u))
    if u == 0 or u == 1:
        return u
    return 1.0 - math.pow(2.0, -8.0 * u) * math.cos(u * math.pi * 2.5)


def _rounded_glass(img, box, radius=22, fill=(18, 22, 30, 185), outline=(255, 255, 255, 70), width=2):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    return Image.alpha_composite(img, ov)


def _text_outline(draw, xy, text, font, fill=(255, 255, 255, 255), stroke=(26, 22, 24, 255), sw=4, anchor='mm'):
    draw.text(xy, text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


SYMS = '▲▼◀→✓'          # not in Poppins-Bold: drawn as shapes (they rendered as '□' boxes before)


def _sym(d, ch, cx, cy, h, fill, stroke=None, sw=0):
    """Draw one symbol centred at (cx, cy), about h px tall."""
    r = h / 2.0
    if ch == '▲': pts = [(cx - r, cy + r * 0.8), (cx + r, cy + r * 0.8), (cx, cy - r * 0.9)]
    elif ch == '▼': pts = [(cx - r, cy - r * 0.8), (cx + r, cy - r * 0.8), (cx, cy + r * 0.9)]
    elif ch == '◀': pts = [(cx + r * 0.8, cy - r), (cx + r * 0.8, cy + r), (cx - r * 0.9, cy)]
    elif ch == '→':
        a = r * 0.28
        pts = [(cx - r * 1.1, cy - a), (cx + r * 0.15, cy - a), (cx + r * 0.15, cy - r * 0.75), (cx + r * 1.1, cy),
               (cx + r * 0.15, cy + r * 0.75), (cx + r * 0.15, cy + a), (cx - r * 1.1, cy + a)]
    elif ch == '✓':
        line = [(cx - r * 0.85, cy), (cx - r * 0.2, cy + r * 0.7), (cx + r * 0.95, cy - r * 0.75)]
        w = max(2, int(h * 0.22))
        if stroke and sw: d.line(line, fill=stroke, width=w + 2 * sw, joint='curve')
        d.line(line, fill=fill, width=w, joint='curve'); return
    else: return
    if stroke and sw: d.polygon(pts, fill=fill, outline=stroke, width=sw)
    else: d.polygon(pts, fill=fill)


def _rich(d, xy, text, font, fill=(255, 255, 255, 255), stroke=None, sw=0):
    """Centre-anchored ('mm') text where SYMS characters are drawn as shapes."""
    size = font.size
    runs, cur = [], ''
    for ch in text:
        if ch in SYMS:
            if cur: runs.append(cur); cur = ''
            runs.append(ch)
        else: cur += ch
    if cur: runs.append(cur)
    sym_w = {'◀': size * 0.62, '→': size * 1.15}
    widths = [sym_w.get(r, size * 0.9) if r in SYMS else font.getlength(r) for r in runs]
    x = xy[0] - sum(widths) / 2.0; cy = xy[1]
    for r, w in zip(runs, widths):
        if r in SYMS: _sym(d, r, x + w / 2.0, cy, size * (0.78 if stroke else 0.62), fill, stroke, max(1, sw // 2) if stroke else 0)
        else: d.text((x, cy), r, font=font, fill=fill, anchor='lm', stroke_width=sw, stroke_fill=stroke)
        x += w


# ---------------------------------------------------------------- word-timed cards (REAL voice time)
import json as _json
_WORDS = _json.load(open(os.path.join(ROOT, 'words.json'), encoding='utf-8'))
_LINES = _json.load(open(os.path.join(ROOT, 'lines.json'), encoding='utf-8'))


def _w(word, line_has):
    """Real start time of `word` inside the first script line containing `line_has`."""
    li = next(l['i'] for l in _LINES if line_has in l['line'])
    return next(x['s'] for x in _WORDS if x.get('line') == li and x['w'].lower().strip('.,!?—"').startswith(word))


def _safe_w(word, line_has):
    try: return _w(word, line_has)
    except StopIteration: return -1.0


def _card(im, s, tr, t0, t1, text, bg, y=340, x0=28, w=None, h=64, size=24, sub=None, sub_col=(255, 235, 150, 255)):
    """Pill card with a springy pop-in at real time t0, gone at t1."""
    if not (t0 <= tr <= t1):
        return im
    u = _spring((tr - t0) / 0.35)
    W = w or int(28 + _font(size * s).getlength(text) / s + 28)
    hh = h + (24 if sub else 0)
    cx = x0 + W / 2.0; cy = y + hh / 2.0
    hw, hh2 = W * u / 2.0, hh * u / 2.0
    if hw < 2: return im
    im = _rounded_glass(im, (int((cx - hw) * s), int((cy - hh2) * s), int((cx + hw) * s), int((cy + hh2) * s)),
                        radius=int(16 * s), fill=bg)
    if u > 0.85:
        d = ImageDraw.Draw(im)
        _rich(d, (int(cx * s), int((y + 32) * s)), text, _font(size * s), stroke=(26, 22, 24, 255), sw=int(3 * s))
        if sub:
            _rich(d, (int(cx * s), int((y + h + 6) * s)), sub, _font(16 * s), fill=sub_col)
    return im


def _story_cards(im, s, tr):
    """The screenplay's quantitative cards, each on its spoken word."""
    try:
        T0 = _w('two', 'tilted two percent'); im = _card(im, s, tr, T0, T0 + 3.2, '2% SLOPE', (22, 145, 210, 225), sub='WATER DRAINS OFF →')
        T0 = _w('half', 'You cut grooves'); im = _card(im, s, tr, T0, T0 + 3.6, '½ IN DEEP · 4 IN APART', (60, 64, 74, 230))
        T0 = _w('twelve', 'twelve hours a day'); im = _card(im, s, tr, T0, T0 + 2.6, '12 H / DAY LYING DOWN', (22, 145, 210, 225))
        T0 = _w('hay', 'Hay, corn'); im = _card(im, s, tr, T0, T0 + 3.2, 'HAY', (120, 150, 60, 235), x0=28)
        T0 = _w('corn', 'Hay, corn'); im = _card(im, s, tr, T0, T0 + 2.8, 'CORN', (214, 160, 30, 235), x0=140)
        T0 = _w('grain', 'Hay, corn'); im = _card(im, s, tr, T0, T0 + 2.4, 'GRAIN', (170, 110, 50, 235), x0=262)
        T0 = _w('thirty', 'Thirty days later'); im = _card(im, s, tr, T0, T0 + 3.8, '30 DAYS LATER', (96, 70, 160, 230), sub='SOUR LIKE SAUERKRAUT')
        T0 = _w('now', 'Now try milking'); T1 = _w('sunset', 'still be on cow')
        if T0 <= tr <= T1 + 1.2:
            n = 1 + int(11 * max(0.0, min(1.0, (tr - T0) / max(0.5, T1 - T0))))
            im = _card(im, s, tr, T0, T1 + 1.2, f'{n} / 200 MILKED', (200, 38, 48, 230), sub='BY HAND, ALL DAY')
        T0 = _w('sixty', 'sixty times a minute'); im = _card(im, s, tr, T0, T0 + 2.8, '60 / MIN', (34, 155, 82, 230), sub='PULL · REST · PULL')
        T0 = _w('hundred', 'a hundred degrees'); im = _card(im, s, tr, T0, T0 + 2.6, '100°F MILK', (215, 45, 45, 230), sub='BACTERIA DOUBLE FAST')
        T0 = _w('twelve', 'twelve hours, every'); T1 = _w('days', 'lose twenty-one')
        if T0 <= tr <= T1 + 1.0:
            im = _calendar(im, s, tr, T0, T1)
        T0 = _w('buzzes', 'your phone buzzes'); im = _card(im, s, tr, T0, T0 + 3.0, 'HEAT ALERT · #101', (30, 32, 40, 235), sub='2:00 AM  ·  BREED HER NOW')
        T0 = _w('chews', 'chews her cud'); T1 = _w('vet', 'call the vet')
        if T0 <= tr <= T1 + 1.6:
            low = tr >= _w('drops', 'If that number drops')
            im = _card(im, s, tr, T0, T1 + 1.6, ('CUD CHEW  6.5 H ▼' if low else 'CUD CHEW  8 H / DAY'),
                       (200, 38, 48, 230) if low else (34, 155, 82, 230), sub=('CALL THE VET ✓' if tr >= T1 else None))
    except StopIteration:
        pass
    return im


def _calendar(im, s, tr, t0, t1):
    """21-day strip: one 12-hour sliver glows red, then the whole strip greys out ('you lose twenty-one days')."""
    u = _spring((tr - t0) / 0.35)
    x0, y0, cw, gap = 28, 372, 26, 4
    W = 21 * (cw + gap) + 24
    im = _rounded_glass(im, (int(x0 * s), int(y0 * s), int((x0 + W * u) * s), int((y0 + 86) * s)), radius=int(16 * s))
    if u < 0.9: return im
    d = ImageDraw.Draw(im)
    lost = tr >= t1 - 0.6
    d.text((int((x0 + 14) * s), int((y0 + 10) * s)), '21-DAY CYCLE' if not lost else '21 DAYS LOST', font=_font(15 * s),
           fill=(255, 120, 110, 255) if lost else (210, 222, 235, 235))
    for k in range(21):
        cx = x0 + 12 + k * (cw + gap)
        col = (90, 94, 104, 255)
        if k == 10 and not lost: col = (235, 77, 75, 255)
        d.rounded_rectangle((int(cx * s), int((y0 + 38) * s), int((cx + cw) * s), int((y0 + 72) * s)), radius=int(5 * s), fill=col)
    if not lost:
        d.text((int((x0 + 12 + 10 * (cw + gap) - 6) * s), int((y0 + 74) * s)), '12 H', font=_font(11 * s), fill=(255, 140, 130, 255))
    return im


def _profit_and_tricks(t):
    """Exact 173.6s Chatterbox energy.json timings: (profit 0..1, delta, tricks 0..10, active_label)."""
    if t < 3.1:
        return 0.25, -1, 0, None
    if t < 12.7:
        return 0.32, 1, 0, "A DAIRY" if 6.5 <= t <= 9.0 else None
    if t < 16.2:
        return 0.22, -1, 0, None
    if t < 20.6:
        return 0.38, 1, 1, "FLOOR SLOPE" if t >= 19.2 else None
    if t < 28.2:
        return 0.18, -1, 1, None
    if t < 34.7:
        return 0.45, 1, 2, "GROOVED FLOOR" if t >= 33.6 else None
    if t < 48.2:
        return 0.24, -1, 2, None
    if t < 55.4:
        return 0.54, 1, 3, "SAND FREESTALL" if t >= 54.0 else None
    if t < 65.5:
        return 0.30, -1, 3, None
    if t < 70.0:
        return 0.62, 1, 4, "FAN & SOAKER LINE" if t >= 68.2 else None
    if t < 75.2:
        return 0.48, -1, 4, None
    if t < 81.8:
        return 0.68, 1, 5, "TMR MIXER" if t >= 80.2 else None
    if t < 86.0:
        return 0.52, -1, 5, None
    if t < 97.4:
        return 0.74, 1, 6, "BUNKER SILO" if t >= 96.0 else None
    if t < 102.4:
        return 0.56, -1, 6, None
    if t < 108.1:
        return 0.80, 1, 7, "MILKING PARLOR" if t >= 106.8 else None
    if t < 115.3:
        return 0.58, -1, 7, None
    if t < 120.6:
        return 0.86, 1, 8, "BULK TANK" if t >= 119.3 else None
    if t < 127.1:
        return 0.66, -1, 8, None
    if t < 134.2:
        return 0.90, 1, 9, "ACTIVITY COLLAR" if 131.5 <= t <= 133.2 else None
    if t < 141.8:
        return 0.52, -1, 9, None
    return 1.0, 1, 10, "DIGESTER" if 155.8 <= t <= 157.5 else None


def composite_frame(in_path, out_path, t, caption_text=None):
    """Apply modern 2D/2.5D motion graphics, glass HUD, charts, and captions onto a rendered PNG."""
    tr = t                    # real voice time (word-timed cards)
    t = TL.old(t)             # cards / HUD below are keyed in design time; caption_text is already real-time
    im = Image.open(in_path).convert('RGBA')
    W, H = im.size
    s = W / 720.0

    profit, delta, tricks, label = _profit_and_tricks(t)

    # 1. Top-Left Glassmorphism PROFIT METER ($) (hidden on Frame 1 pure hook for clean impact)
    if 3.2 <= t <= 167.5:
        bx0, by0, bx1, by1 = int(28 * s), int(84 * s), int(258 * s), int(156 * s)
        im = _rounded_glass(im, (bx0, by0, bx1, by1), radius=int(20 * s))
        d = ImageDraw.Draw(im)
        d.text((bx0 + int(18 * s), by0 + int(12 * s)), "FARM PROFIT", font=_font(15 * s), fill=(210, 222, 235, 230))
        bar_col = (46, 204, 113, 255) if delta >= 0 else (235, 77, 75, 255)
        arrow = "▲" if delta >= 0 else "▼"
        _rich(d, (bx1 - int(28 * s), by0 + int(22 * s)), f"${arrow}", _font(17 * s), fill=bar_col)
        # Progress track + animated bar
        tx0, ty0, tx1, ty1 = bx0 + int(18 * s), by0 + int(40 * s), bx1 - int(18 * s), by0 + int(56 * s)
        d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=int(8 * s), fill=(255, 255, 255, 45))
        fill_w = max(int(14 * s), int((tx1 - tx0) * profit))
        d.rounded_rectangle((tx0, ty0, tx0 + fill_w, ty1), radius=int(8 * s), fill=bar_col)

        # (the DAIRY TRICKS N/10 pill was removed at the user's request)

    # 3. Beat-Specific Modern 2D Animated Charts & Graphic Cards
    # A. VHS REWIND Scanlines & ◀◀ REWIND Pill (synced to 173.6s Chatterbox timings!)
    if (3.1 <= t <= 4.3) or (27.8 <= t <= 28.6) or (47.7 <= t <= 48.5):
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for y in range(0, H, int(14 * s)):
            od.line([(0, y), (W, y)], fill=(255, 255, 255, 32), width=int(2 * s))
        im = Image.alpha_composite(im, ov)
        im = _rounded_glass(im, (int(28 * s), int(172 * s), int(260 * s), int(230 * s)),
                            radius=int(16 * s), fill=(230, 57, 70, 225))
        d = ImageDraw.Draw(im)
        _rich(d, (int(144 * s), int(201 * s)), "◀◀ REWIND", _font(26 * s), stroke=(26, 22, 24, 255), sw=int(3 * s))

    # B. Animated 2D Bar Chart: MATTRESS 2x LAME vs SAND 1x (43.5 - 47.8s)
    if 43.5 <= t <= 47.8:
        u = _spring((t - 43.5) / 0.6)
        cx0, cy0, cx1, cy1 = W - int(310 * s), int(185 * s), W - int(28 * s), int(435 * s)
        im = _rounded_glass(im, (cx0, cy0, cx1, cy1), radius=int(22 * s))
        d = ImageDraw.Draw(im)
        d.text(((cx0 + cx1) // 2, cy0 + int(24 * s)), "LIMPING COWS", font=_font(18 * s),
               fill=(255, 255, 255, 240), anchor='mm')
        base_y = cy1 - int(48 * s)
        h_mat = int(145 * s * u)
        h_snd = int(70 * s * u)
        d.rounded_rectangle((cx0 + int(36 * s), base_y - h_mat, cx0 + int(118 * s), base_y),
                            radius=int(10 * s), fill=(235, 77, 75, 255))
        d.rounded_rectangle((cx0 + int(162 * s), base_y - h_snd, cx0 + int(244 * s), base_y),
                            radius=int(10 * s), fill=(46, 204, 113, 255))
        _text_outline(d, (cx0 + int(77 * s), base_y - h_mat - int(18 * s)), "2x", _font(24 * s), fill=(255, 110, 110, 255), sw=int(3 * s))
        _text_outline(d, (cx0 + int(203 * s), base_y - h_snd - int(18 * s)), "1x", _font(22 * s), fill=(110, 255, 160, 255), sw=int(3 * s))
        d.text((cx0 + int(77 * s), base_y + int(22 * s)), "MATTRESS", font=_font(14 * s), fill=(235, 235, 240, 240), anchor='mm')
        d.text((cx0 + int(203 * s), base_y + int(22 * s)), "SAND", font=_font(14 * s), fill=(235, 235, 240, 240), anchor='mm')

    # C. July Heat 70°F + HUMID Warning Card (56.5 - 62.2s)
    if 56.5 <= t <= 62.2:
        im = _rounded_glass(im, (int(28 * s), int(180 * s), int(300 * s), int(258 * s)),
                            radius=int(18 * s), fill=(230, 82, 24, 220))
        d = ImageDraw.Draw(im)
        _text_outline(d, (int(164 * s), int(206 * s)), "70°F + HUMID", _font(24 * s), sw=int(3 * s))
        _rich(d, (int(164 * s), int(238 * s)), "MILK DROPS ▼", _font(16 * s), fill=(255, 235, 150, 255))

    # D. Grade-A Legal Stamp & 38°F Bulk Tank Badge (109.5 - 120.5s)
    if _safe_w('law', 'By law') <= tr <= _safe_w('batch', 'dump the whole batch') + 0.6:
        im = _rounded_glass(im, (int(28 * s), int(180 * s), int(345 * s), int(265 * s)),
                            radius=int(18 * s), fill=(200, 38, 48, 225))
        d = ImageDraw.Draw(im)
        _text_outline(d, (int(186 * s), int(208 * s)), "GRADE A LAW", _font(20 * s), fill=(255, 225, 90, 255), sw=int(2 * s))
        _text_outline(d, (int(186 * s), int(240 * s)), "≤ 45°F IN 2 HRS", _font(24 * s), sw=int(3 * s))
    elif _safe_w('chilled', 'chilled tank') <= tr <= _safe_w('tank', "That's the bulk tank") + 1.0:
        im = _rounded_glass(im, (int(28 * s), int(180 * s), int(270 * s), int(252 * s)),
                            radius=int(18 * s), fill=(22, 145, 210, 225))
        d = ImageDraw.Draw(im)
        _rich(d, (int(149 * s), int(216 * s)), "38°F SAFE ✓", _font(26 * s), stroke=(26, 22, 24, 255), sw=int(3 * s))

    # E. 21-Day Heat Calendar & Activity Spike Graph (121.0 - 132.5s)
    if _safe_w('smart', 'wears a smart collar') <= tr <= _safe_w('collar', "That's the activity collar") + 1.0:
        cx0, cy0, cx1, cy1 = W - int(320 * s), int(180 * s), W - int(28 * s), int(345 * s)
        im = _rounded_glass(im, (cx0, cy0, cx1, cy1), radius=int(20 * s))
        d = ImageDraw.Draw(im)
        d.text(((cx0 + cx1) // 2, cy0 + int(22 * s)), "ACTIVITY COLLAR (#101)", font=_font(15 * s),
               fill=(255, 255, 255, 235), anchor='mm')
        pts = [(cx0 + int(24 * s), cy1 - int(34 * s)), (cx0 + int(90 * s), cy1 - int(38 * s)),
               (cx0 + int(150 * s), cy1 - int(44 * s)), (cx0 + int(200 * s), cy1 - int(115 * s)),
               (cx0 + int(265 * s), cy1 - int(124 * s))]
        d.line(pts, fill=(46, 235, 130, 255), width=int(5 * s))
        d.ellipse((pts[-1][0] - int(7 * s), pts[-1][1] - int(7 * s), pts[-1][0] + int(7 * s), pts[-1][1] + int(7 * s)),
                  fill=(255, 214, 48, 255))
        _rich(d, ((cx0 + cx1) // 2, cy1 - int(16 * s)), "HEAT ALERT → 2:00 AM PING!", _font(14 * s),
              fill=(255, 214, 48, 255))

    # F. 15 Tons/Day & Circular Economy Digester Payoff (135.6 - 157.2s)
    if 135.6 <= t <= 157.2:
        is_dig = t >= 141.8
        bg = (34, 155, 82, 230) if is_dig else (215, 45, 45, 230)
        txt = "MANURE → POWER + CORN!" if is_dig else "15 TONS / DAY"
        im = _rounded_glass(im, (int(28 * s), int(180 * s), int(380 * s), int(252 * s)), radius=int(18 * s), fill=bg)
        d = ImageDraw.Draw(im)
        _rich(d, (int(204 * s), int(216 * s)), txt, _font(23 * s), stroke=(26, 22, 24, 255), sw=int(3 * s))

    # 3b. Word-timed story cards from the screenplay
    im = _story_cards(im, s, tr)

    # 4. Yellow "THAT'S THE ___" Part Label Pill (Upper-Middle Safe Zone)
    if label:
        d = ImageDraw.Draw(im)
        _text_outline(d, (W // 2, int(295 * s)), label, _font(36 * s),
                      fill=(255, 224, 54, 255), stroke=(26, 22, 24, 255), sw=int(5 * s))

    # 5. Crisp Lower-Third Kinetic Caption (y = 0.78)
    if caption_text:
        d = ImageDraw.Draw(im)
        _text_outline(d, (W // 2, int(H * 0.78)), caption_text, _font(44 * s),
                      fill=(255, 255, 255, 255), stroke=(22, 18, 20, 255), sw=int(6 * s))

    im.convert('RGB').save(out_path, quality=94)
