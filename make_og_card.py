#!/usr/bin/env python3
"""예일미술학원 링크 미리보기(OG) 가로형 이미지 1200x630 생성."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SITE = os.path.dirname(os.path.abspath(__file__))          # github-pages-yale-art
LOGO = os.path.join(SITE, 'assets', 'logo-lockup.png')

_here = SITE
while not os.path.isdir(os.path.join(_here, '.fonts')):
    _parent = os.path.dirname(_here)
    if _parent == _here:
        raise SystemExit('.fonts 폴더를 찾지 못했습니다')
    _here = _parent
FONT_DIR = os.path.join(_here, '.fonts')
OUT = os.path.join(SITE, 'assets', 'og-card.jpg')

W, H = 1200, 630
NAVY = (22, 42, 69)
GOLD = (194, 157, 89)
GOLD_DEEP = (156, 123, 62)
MUTED = (90, 86, 79)

BOLD = os.path.join(FONT_DIR, 'Pretendard-Bold.ttf')
MED = os.path.join(FONT_DIR, 'Pretendard-Medium.ttf')


def font(path, size):
    return ImageFont.truetype(path, size)


def track_width(f, text, tracking):
    if not text:
        return 0
    return sum(f.getlength(ch) + tracking for ch in text) - tracking


def draw_tracked(d, text, f, fill, center_x, top, tracking=0.0):
    """가운데 정렬 + 자간 적용. 실제 잉크 높이(px)를 돌려준다."""
    x = center_x - track_width(f, text, tracking) / 2
    for ch in text:
        d.text((x, top), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking
    b = f.getbbox(text)
    return b[3] - b[1]


def make_background():
    t = np.linspace(0.0, 1.0, H)[:, None, None]
    top = np.array([255, 255, 255], dtype=float)
    bot = np.array([246, 240, 226], dtype=float)
    arr = top + (bot - top) * t

    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W * 0.5) / 620.0) ** 2 + ((yy - H * 0.30) / 300.0) ** 2))
    arr = arr + glow[..., None] * np.array([8, 6, 2], dtype=float)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')


def rounded_frame(img, inset, radius, width, color, alpha):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([inset, inset, W - 1 - inset, H - 1 - inset],
                        radius=radius, outline=color + (alpha,), width=width)
    return Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')


def main():
    img = make_background()
    img = rounded_frame(img, 28, 26, 2, GOLD, 205)   # 바깥 얇은 골드 테두리
    img = rounded_frame(img, 40, 18, 1, GOLD, 90)    # 안쪽 헤어라인
    d = ImageDraw.Draw(img)

    # ── 표시할 내용 ──
    badge_text = '좋은그림 좋은결과'
    headline = '원장직강 개인별 밀착케어 수업'
    sub = '미대입시 · 예고·예중 · 초등 심화'
    tel = 'T. 032-561-3501'
    sep = '  ·  '
    addr = '청라 더스페이스타워 902호'

    bf, hf, sf = font(MED, 21), font(BOLD, 44), font(MED, 24)
    cf, af = font(BOLD, 24), font(MED, 22)

    logo = Image.open(LOGO).convert('RGBA')
    logo = logo.crop(logo.getbbox())
    lh = 104
    lw = round(logo.width * lh / logo.height)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    # 흰 글씨 로고를 원래 색 그대로 쓰기 위한 딥네이비 배지
    nbx, nby = 46, 30
    nbw, nbh = lw + nbx * 2, lh + nby * 2

    badge_h = 40
    badge_pad = 24
    badge_w = track_width(bf, badge_text, 1.2) + badge_pad * 2

    h_ink = hf.getbbox(headline)
    h_ink_h = h_ink[3] - h_ink[1]
    s_ink = sf.getbbox(sub)
    s_ink_h = s_ink[3] - s_ink[1]
    c_ink = cf.getbbox(tel)
    c_ink_h = c_ink[3] - c_ink[1]

    gap_logo_badge = 26
    gap_badge_head = 26
    gap_head_sub = 14
    gap_sub_rule = 22
    gap_rule_contact = 24

    total = (nbh + gap_logo_badge + badge_h + gap_badge_head + h_ink_h
             + gap_head_sub + s_ink_h + gap_sub_rule + 1
             + gap_rule_contact + c_ink_h)
    y = round((H - total) / 2) - 4
    print('total', total, 'top', y, 'bottom', H - (y + total))

    # ── 로고 (딥네이비 배지 위) ──
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    nx0 = (W - nbw) / 2
    ld.rounded_rectangle([nx0, y, nx0 + nbw, y + nbh], radius=22, fill=NAVY + (255,))
    img = Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')
    img.paste(logo, ((W - lw) // 2, y + nby), logo)
    d = ImageDraw.Draw(img)
    y += nbh + gap_logo_badge

    # ── 골드 배지: 좋은그림 좋은결과 ──
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    bx0 = (W - badge_w) / 2
    ld.rounded_rectangle([bx0, y, bx0 + badge_w, y + badge_h],
                         radius=badge_h / 2, fill=(255, 251, 241, 205),
                         outline=GOLD + (170,), width=1)
    img = Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')
    d = ImageDraw.Draw(img)
    b_ink = bf.getbbox(badge_text)
    b_ink_h = b_ink[3] - b_ink[1]
    draw_tracked(d, badge_text, bf, GOLD_DEEP, W / 2,
                 y + (badge_h - b_ink_h) / 2 - b_ink[1], tracking=1.2)
    y += badge_h + gap_badge_head

    # ── 메인 카피 ──
    draw_tracked(d, headline, hf, NAVY, W / 2, y - h_ink[1], tracking=-1.0)
    y += h_ink_h + gap_head_sub

    # ── 과정 라인 ──
    draw_tracked(d, sub, sf, MUTED, W / 2, y - s_ink[1], tracking=0.6)
    y += s_ink_h + gap_sub_rule

    # ── 골드 구분선 ──
    rw = 132
    d.line([(W / 2 - rw / 2, y), (W / 2 + rw / 2, y)], fill=GOLD, width=1)
    y += 1 + gap_rule_contact

    # ── 연락처 ──
    wt = track_width(cf, tel, 0.3)
    ws = track_width(af, sep, 0)
    wa = track_width(af, addr, 0.3)
    x = W / 2 - (wt + ws + wa) / 2
    for ch in tel:
        d.text((x, y - c_ink[1]), ch, font=cf, fill=NAVY)
        x += cf.getlength(ch) + 0.3
    for ch in sep:
        d.text((x, y - c_ink[1] + 2), ch, font=af, fill=GOLD_DEEP)
        x += af.getlength(ch)
    for ch in addr:
        d.text((x, y - c_ink[1] + 2), ch, font=af, fill=MUTED)
        x += af.getlength(ch) + 0.3

    img.convert('RGB').save(OUT, 'JPEG', quality=93, subsampling=0,
                            progressive=True, optimize=True)
    print('saved', OUT, os.path.getsize(OUT), 'bytes', Image.open(OUT).size)


if __name__ == '__main__':
    main()
