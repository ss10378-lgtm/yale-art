# -*- coding: utf-8 -*-
"""로컬/라이브 카드 QA — 430x932 모바일 뷰포트, 콘솔 오류·요소·겹침 확인"""
import os, sys, json, subprocess, time
os.environ['LD_LIBRARY_PATH'] = '/workspace/.pw/libs'
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/workspace/.pw'
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/card.html'
shot = sys.argv[2] if len(sys.argv) > 2 else None

errors, console = [], []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--font-render-hinting=none'])
    ctx = b.new_context(viewport={'width': 430, 'height': 932}, device_scale_factor=2,
                        is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
    pg = ctx.new_page()
    pg.on('console', lambda m: (console.append((m.type, m.text)), errors.append(m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.on('requestfailed', lambda r: errors.append('requestfailed: ' + r.url + ' ' + str(r.failure)))
    resp = pg.goto(url, wait_until='load')
    pg.wait_for_timeout(1500)

    info = pg.evaluate("""() => {
      const q = s => document.querySelector(s);
      const vis = el => { if(!el) return null; const r = el.getBoundingClientRect(); const st = getComputedStyle(el);
        return {x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height),
                display:st.display, visibility:st.visibility}; };
      const overflows = [];
      document.querySelectorAll('#cardScreen .bc-btn, #cardScreen .bc-row, #cardScreen .bc-status, #cardScreen .bc-name, #cardScreen .bc-courses, #cardScreen .bc-foot').forEach(el=>{
        const r = el.getBoundingClientRect();
        if(r.width === 0) return;
        if(r.right > window.innerWidth + 0.5 || r.left < -0.5) overflows.push({cls:el.className, txt:(el.textContent||'').trim().slice(0,30), right:Math.round(r.right), left:Math.round(r.left)});
        // 잘림(텍스트가 박스 넘침)
        if(el.scrollWidth > el.clientWidth + 1) overflows.push({cls:el.className, txt:(el.textContent||'').trim().slice(0,30), scrollW:el.scrollWidth, clientW:el.clientWidth});
      });
      return {
        title: document.title,
        bodyClass: document.body.className,
        statusCode: 'ok',
        status: q('#bcStatusText') ? q('#bcStatusText').textContent : null,
        statusState: q('#bcStatus') ? q('#bcStatus').getAttribute('data-state') : null,
        buttons: Array.from(document.querySelectorAll('#cardScreen .bc-btn')).map(e=>(e.textContent||'').replace(/\\s+/g,' ').trim()),
        ids: ['bcSave','bcImgSave','bcShare','bcQrBtn','bcQrPanel','bcVcardSheet','bcImgSheet','bcQr'].map(id=>[id, !!document.getElementById(id)]),
        logo: vis(q('.bc-logo')),
        hero: vis(q('.bc-hero')),
        grid: vis(q('.bc-grid')),
        docH: document.documentElement.scrollHeight,
        innerH: window.innerHeight,
        overflows,
        scripts: Array.from(document.scripts).map(s=>s.src || 'inline:' + s.textContent.length),
        gasBanner: !!document.querySelector('iframe[src*="script.google"]') || /Apps Script/i.test(document.body.innerText),
        ogImage: (document.querySelector('meta[property="og:image"]')||{}).content,
      };
    }""")
    # QR 토글 동작 + 실제 QR URL 해독용 PNG
    pg.click('#bcQrBtn')
    pg.wait_for_timeout(900)
    qr = pg.evaluate("""() => {
      const p = document.getElementById('bcQrPanel');
      const svg = p.querySelector('svg');
      return {on: p.classList.contains('on'), hasSvg: !!svg, aria: document.getElementById('bcQrBtn').getAttribute('aria-expanded'),
              panelH: Math.round(p.getBoundingClientRect().height)};
    }""")
    pg.wait_for_timeout(300)
    if shot:
        pg.evaluate("() => document.getElementById('bcQrPanel').scrollIntoView({block:'center'})")
        pg.wait_for_timeout(400)
    if shot:
        # 고정(fixed) 컨테이너를 문서 흐름으로 바꿔 전체 명함을 한 장에 담는다(캡처 전용)
        pg.add_style_tag(content='#cardScreen{position:static !important;height:auto !important;} #toast{display:none !important;}')
        pg.wait_for_timeout(300)
        pg.screenshot(path=shot, full_page=True)

    # 이미지 실제 로딩 확인
    img = pg.evaluate("""() => { const i = document.getElementById('bcImgPreview'); return {src:i.getAttribute('src'), complete:i.complete, w:i.naturalWidth, h:i.naturalHeight}; }""")
    b.close()

print(json.dumps({'info': info, 'qr': qr, 'img': img, 'errors': errors, 'console': console[-10:]}, ensure_ascii=False, indent=2))
