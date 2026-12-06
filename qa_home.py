# -*- coding: utf-8 -*-
"""공식 소개 페이지(index.html) QA — PC 1440 / 모바일 430 스크린샷, 구조화 데이터·금지어·넘침 점검.

사용: python3 qa_home.py [url] [outdir]
  기본 url  : file://<이 폴더>/index.html
  기본 outdir: ../소개페이지-스크린샷
"""
import json
import os
import sys

os.environ['LD_LIBRARY_PATH'] = '/workspace/.pw/libs'
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/workspace/.pw'
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'file://' + os.path.join(HERE, 'index.html')
outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), '소개페이지-스크린샷')
os.makedirs(outdir, exist_ok=True)

FORBIDDEN = ['취미반', '성인', '기초디자인', '유치부']

CHECK_JS = """() => {
  const q = s => document.querySelector(s);
  const out = {
    title: document.title,
    h1: (q('h1') ? q('h1').innerText : '').replace(/\\s+/g,' ').trim(),
    h2s: [...document.querySelectorAll('h2')].map(e => e.innerText.trim()),
    sections: document.querySelectorAll('main section').length,
    faqCount: document.querySelectorAll('.faq details').length,
    ldCount: document.querySelectorAll('script[type="application/ld+json"]').length,
    bodyText: document.body.innerText,
    imgs: [...document.querySelectorAll('img')].map(i => ({src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth})),
    links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')),
    overflow: [],
    docScrollW: document.documentElement.scrollWidth,
    winW: window.innerWidth
  };
  document.querySelectorAll('main *, header *, footer *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0) return;
    if (r.right > window.innerWidth + 1 || r.left < -1) {
      out.overflow.push({tag: el.tagName, cls: (el.className || '').toString().slice(0,40), txt: (el.textContent||'').trim().slice(0,30),
                         right: Math.round(r.right), left: Math.round(r.left)});
    }
  });
  out.overflow = out.overflow.slice(0, 12);
  return out;
}"""

errors = []
results = {}

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--font-render-hinting=none'])

    # ── PC 1440 ──
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append((m.type, m.text)) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append(('pageerror', str(e))))
    pg.on('requestfailed', lambda r: errors.append(('requestfailed', r.url)))
    resp = pg.goto(url, wait_until='load')
    pg.wait_for_timeout(1200)
    results['pc_status'] = resp.status if resp else None
    results['pc'] = pg.evaluate(CHECK_JS)
    pg.screenshot(path=os.path.join(outdir, 'pc-1440-hero.png'))
    pg.screenshot(path=os.path.join(outdir, 'pc-1440-full.png'), full_page=True)
    # 섹션별
    for sel, name in [('#about', 'pc-about'), ('#courses', 'pc-courses'), ('#results', 'pc-results'),
                      ('#faq', 'pc-faq'), ('#visit', 'pc-visit')]:
        el = pg.query_selector(sel)
        if el:
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(outdir, name + '.png'))
    ctx.close()

    # ── 모바일 430 ──
    ctx = b.new_context(viewport={'width': 430, 'height': 932}, device_scale_factor=2,
                        is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append((m.type, m.text)) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append(('pageerror', str(e))))
    pg.goto(url, wait_until='load')
    pg.wait_for_timeout(1200)
    results['mobile'] = pg.evaluate(CHECK_JS)
    pg.screenshot(path=os.path.join(outdir, 'mobile-430-hero.png'))
    pg.screenshot(path=os.path.join(outdir, 'mobile-430-full.png'), full_page=True)
    for sel, name in [('#about', 'mobile-about'), ('#courses', 'mobile-courses'), ('#results', 'mobile-results'),
                      ('#faq', 'mobile-faq'), ('#visit', 'mobile-visit')]:
        el = pg.query_selector(sel)
        if el:
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(outdir, name + '.png'))
    ctx.close()
    b.close()

# ── 구조화 데이터 검증 ──
ld_report = []
html = open(os.path.join(HERE, 'index.html'), encoding='utf-8').read()
import re
for i, m in enumerate(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)):
    try:
        data = json.loads(m.group(1))
        types = []
        for node in data.get('@graph', [data]):
            types.append(node.get('@type'))
        ld_report.append({'block': i + 1, 'ok': True, 'types': types})
    except Exception as e:  # noqa: BLE001
        ld_report.append({'block': i + 1, 'ok': False, 'error': str(e)})

body = results.get('pc', {}).get('bodyText', '')
forbidden_hits = {w: body.count(w) for w in FORBIDDEN if w in body}

summary = {
    'url': url,
    'pc_status': results.get('pc_status'),
    'ld_json': ld_report,
    'forbidden_hits': forbidden_hits,
    'errors': errors,
    'pc': {k: v for k, v in results.get('pc', {}).items() if k != 'bodyText'},
    'mobile': {k: v for k, v in results.get('mobile', {}).items() if k != 'bodyText'},
    'outdir': outdir,
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
