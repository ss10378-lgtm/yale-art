#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""청라예일미술학원 공식 소개 페이지 링크 미리보기(OG) 이미지 1200x630 생성.

출력: assets/og-home.jpg  (index.html 의 og:image)
사용: python3 make_og_home.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SITE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(SITE, 'assets', 'logo.png')
OUT = os.path.join(SITE, 'assets', 'og-home.jpg')

_here = SITE
while not os.path.isdir(os.path.join(_here, '.fonts')):
    _parent = os.path.dirname(_here)
    if _parent == _here:
        raise SystemExit('.fonts 폴더를 찾지 못했습니다')
    _here = _parent
FONT_DIR = os.path.join(_here, '.fonts')

W, H = 1200, 630
NAVY_TOP = np.array([19, 32, 56], dtype=float)
NAVY_BOT = np.array([14, 23, 38], dtype=float)
GOLD = (197, 155, 95)
GOLD_LIGHT = (227, 200, 139)
WHITE = (248, 250, 252)
MUTED = (185, 198, 216)
MUTED2 = (159, 176, 198)

BOLD = os.path.join(FONT_DIR, 'Pretendard-Bold.ttf')
MED = os.path.join(FONT_DIR, 'Pretendard-Medium.ttf')
REG = os.path.join(FONT_DIR, 'Pretendard-Regular.ttf')


def font(path, size):
    return ImageFont.truetype(path, size)


def track_width(f, text, tracking):
    if not text:
        return 0
    return sum(f.getlength(ch) + tracking for ch in text) - tracking


def draw_tracked(d, text, f, fill, x, top, tracking=0.0):
    for ch in text:
        d.text((x, top), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking
    return x


def background():
    t = np.linspace(0.0, 1.0, H)[:, None, None]
    arr = NAVY_TOP + (NAVY_BOT - NAVY_TOP) * t
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W * 0.80) / 560.0) ** 2 + ((yy + H * 0.15) / 380.0) ** 2))
    arr = arr + glow[..., None] * np.array([34, 22, 2], dtype=float)
    glow2 = np.exp(-(((xx - W * 0.10) / 520.0) ** 2 + ((yy - H * 1.05) / 300.0) ** 2))
    arr = arr + glow2[..., None] * np.array([12, 9, 2], dtype=float)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')


def rounded_logo(size, radius_ratio=0.225):
    logo = Image.open(LOGO).convert('RGBA').resize((size, size), Image.LANCZOS)
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1],
                                           radius=int(size * radius_ratio), fill=255)
    logo.putalpha(mask)
    return logo


def main():
    img = background()
    d = ImageDraw.Draw(img)

    # 상단 골드 라인
    d.rectangle([0, 0, W, 5], fill=(139, 106, 46))
    d.rectangle([W * 0.28, 0, W * 0.72, 5], fill=(233, 211, 161))

    # 로고
    logo_size = 150
    logo = rounded_logo(logo_size)
    lx, ly = 78, 80
    ring = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ring).rounded_rectangle(
        [lx - 3, ly - 3, lx + logo_size + 2, ly + logo_size + 2],
        radius=int(logo_size * 0.225) + 3, outline=GOLD_LIGHT + (110,), width=2)
    img = Image.alpha_composite(img.convert('RGBA'), ring).convert('RGB')
    img.paste(logo, (lx, ly), logo)
    d = ImageDraw.Draw(img)

    # 텍스트 블록
    tx = 262
    f_kicker = font(BOLD, 21)
    draw_tracked(d, '인천 청라 · 미대입시 · 예고·예중 · 초등 심화', f_kicker,
                 GOLD_LIGHT, tx, 84, tracking=1.2)

    f_name = font(BOLD, 76)
    d.text((tx - 3, 122), '청라예일미술학원', font=f_name, fill=WHITE)

    f_en = font(BOLD, 15)
    draw_tracked(d, 'YALE ART ACADEMY · CHEONGNA', f_en, (200, 168, 106), tx, 222, tracking=3.4)

    # 골드 헤어라인
    d.rectangle([tx, 262, tx + 108, 263], fill=GOLD)

    f_tag = font(BOLD, 34)
    d.text((tx - 2, 288), '좋은그림 좋은결과', font=f_tag, fill=(239, 225, 191))
    f_tag2 = font(MED, 31)
    d.text((tx - 2, 336), '원장직강 개인별 밀착케어 수업', font=f_tag2, fill=(239, 225, 191))

    f_info = font(MED, 23)
    d.text((78, 466), '인천광역시 서해구 청라커낼로288번길 10, 902호 더스페이스타워',
           font=f_info, fill=MUTED)
    f_tel = font(BOLD, 30)
    d.text((78, 512), 'T. 032-561-3501', font=f_tel, fill=WHITE)

    f_hours = font(REG, 21)
    d.text((78, 562), '평일 14:00~22:00 · 토 10:00~13:00 · 일 휴무', font=f_hours, fill=MUTED2)

    # 하단 얇은 골드 테두리
    d.rectangle([0, H - 4, W, H], fill=(139, 106, 46))

    img.convert('RGB').save(OUT, 'JPEG', quality=92, optimize=True, progressive=True)
    print(OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
