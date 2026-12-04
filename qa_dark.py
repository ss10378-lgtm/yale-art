# -*- coding: utf-8 -*-
"""다크모드 방어 QA — 라이트/에뮬레이션 다크/강제 다크 시뮬레이션 3종 스크린샷 + 로고 대비 측정

사용: python3 qa_dark.py <url> <out_dir> [tag]
"""
import os, sys, json, io
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.pw/libs')
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw')
from playwright.sync_api import sync_playwright
from PIL import Image

url = sys.argv[1] if len(sys.argv) > 1 else 'https://ss10378-lgtm.github.io/yale-art/card.html'
out = sys.argv[2] if len(sys.argv) > 2 else 'qa'
tag = sys.argv[3] if len(sys.argv) > 3 else 'shot'
os.makedirs(out, exist_ok=True)

# 안드로이드 강제 다크(삼성 인터넷/WebView) 근사: 배경·글자색은 어둡게 매핑되고 이미지는 그대로 남는다.
FORCE_DARK_CSS = """
/* iOS 스마트 반전·안드로이드 강제 다크 근사: 화면 색은 뒤집히고 이미지는 그대로 유지된다 */
html{filter:invert(1) hue-rotate(180deg) !important;background:#fff !important;}
img{filter:invert(1) hue-rotate(180deg) !important;}
"""

EXTRACT = """() => {
  const q = s => document.querySelector(s);
  const r = el => { const b = el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)}; };
  const bg = el => getComputedStyle(el).backgroundColor;
  return {
    logo: q('.bc-logo') ? {...r(q('.bc-logo')), src: q('.bc-logo').getAttribute('src').slice(0,40), natural: [q('.bc-logo').naturalWidth, q('.bc-logo').naturalHeight]} : null,
    hero: q('.bc-hero') ? {...r(q('.bc-hero')), bg: bg(q('.bc-hero')), color: getComputedStyle(q('.bc-hero')).color} : null,
    bodyBg: getComputedStyle(document.body).backgroundColor,
    bodyColor: getComputedStyle(document.body).color,
    colorScheme: getComputedStyle(document.documentElement).colorScheme,
    metaScheme: (document.querySelector('meta[name=\"color-scheme\"]')||{}).content || null,
    metaSupported: (document.querySelector('meta[name=\"supported-color-schemes\"]')||{}).content || null,
    name: q('.bc-name') ? {txt:q('.bc-name').textContent.trim(), color:getComputedStyle(q('.bc-name')).color} : null,
    primaryBtn: q('.bc-primary') ? {color:getComputedStyle(q('.bc-primary')).color, bg:bg(q('.bc-primary'))} : null,
    btn1: q('.bc-body .bc-btn') ? {txt:(q('.bc-body .bc-btn').textContent||'').replace(/\\s+/g,' ').trim().slice(0,24), color:getComputedStyle(q('.bc-body .bc-btn')).color, bg:bg(q('.bc-body .bc-btn'))} : null,
    row1: q('.bc-row dd') ? {color:getComputedStyle(q('.bc-row dd')).color} : null,
    docH: document.documentElement.scrollHeight,
    overflowX: document.documentElement.scrollWidth > window.innerWidth + 1
  };
}"""

def contrast_stats(sub):
    """이미지 영역 안에서 어두운 픽셀(로고 글씨)과 밝은 픽셀(배경)의 밝기 대비를 계산."""
    g = sub.convert('L')
    px = list(g.getdata())
    hist = [0]*256
    for v in px: hist[v] += 1
    n = len(px)
    dark = sum(hist[:70]) / n        # 0~69 (어두운 잉크)
    light = sum(hist[200:]) / n      # 200~255 (밝은 바탕)
    p = sorted(i for i in range(256) for _ in range(min(hist[i], 4000)))
    p05 = p[int(len(p)*0.05)]; p95 = p[int(len(p)*0.95)]
    return {'dark_ratio': round(dark, 4), 'light_ratio': round(light, 4), 'p05': p05, 'p95': p95,
            'range': p95 - p05}

def run(name, color_scheme, force_dark):
    path = os.path.join(out, f'{tag}-{name}.png')
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox', '--font-render-hinting=none'])
        ctx = b.new_context(viewport={'width': 430, 'height': 932}, device_scale_factor=2,
                            color_scheme=color_scheme, is_mobile=True, has_touch=True,
                            user_agent='Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('requestfailed', lambda r: errs.append('requestfailed: ' + r.url))
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(1600)
        if force_dark:
            pg.add_style_tag(content=FORCE_DARK_CSS)
            pg.wait_for_timeout(300)
        info = pg.evaluate(EXTRACT)
        box = pg.evaluate("() => { const i=document.querySelector('.bc-logo'); const b=i.getBoundingClientRect(); return {x:b.x-6,y:b.y-6,w:b.width+12,h:b.height+12}; }")
        # 화면 전체(뷰포트) 스크린샷 + 로고 확대
        pg.screenshot(path=path.replace('.png', '-top.png'))
        pg.add_style_tag(content='#cardScreen{position:static !important;height:auto !important;}')
        pg.wait_for_timeout(250)
        pg.screenshot(path=path, full_page=True)
        if force_dark:
            pg.add_style_tag(content=FORCE_DARK_CSS)
            pg.wait_for_timeout(200)
        clip = {'x': max(box['x'],0), 'y': max(box['y'],0), 'width': box['w'], 'height': box['h']}
        try:
            pg.screenshot(path=path.replace('.png', '-logo.png'), clip=clip)
        except Exception as e:
            errs.append('logo shot: ' + str(e))
        b.close()
    logo_img = Image.open(path.replace('.png', '-logo.png')) if os.path.exists(path.replace('.png', '-logo.png')) else None
    stats = contrast_stats(logo_img) if logo_img else None
    return {'view': name, 'color_scheme': color_scheme, 'force_dark_css': force_dark,
            'page': info, 'logo_pixel': stats, 'errors': errs,
            'shots': [os.path.basename(path), os.path.basename(path.replace('.png','-logo.png')), os.path.basename(path.replace('.png','-top.png'))]}

res = [run('light', 'light', False), run('dark', 'dark', False), run('forced-dark', 'dark', True)]
print(json.dumps(res, ensure_ascii=False, indent=2))
