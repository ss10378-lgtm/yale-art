# -*- coding: utf-8 -*-
"""모바일 명함 다크(딥네이비)·라이트 QA — 430×932 스크린샷 + 색/대비/넘침 검사

사용: python3 qa_navy.py <url-or-file> <out_dir> [tag]
산출: {tag}-light.png / {tag}-dark.png (전체), -top.png(첫 화면), -qr.png, -sheet.png
"""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.pw/libs')
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw')
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else 'https://ss10378-lgtm.github.io/yale-art/card.html'
out = sys.argv[2] if len(sys.argv) > 2 else 'qa_navy'
tag = sys.argv[3] if len(sys.argv) > 3 else 'shot'
os.makedirs(out, exist_ok=True)

EXTRACT = """() => {
  const q = s => document.querySelector(s);
  const cs = el => el ? getComputedStyle(el) : null;
  const rgb = s => { const m = /rgba?\\((\\d+), ?(\\d+), ?(\\d+)/.exec(s||''); return m ? m.slice(1,4).map(Number) : null; };
  const lum = c => { if(!c) return null; const a = c.map(v => { v/=255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); }); return +(0.2126*a[0]+0.7152*a[1]+0.0722*a[2]).toFixed(4); };
  const ratio = (a,b) => { const L1 = lum(rgb(a)), L2 = lum(rgb(b)); if(L1==null||L2==null) return null; const hi=Math.max(L1,L2), lo=Math.min(L1,L2); return +((hi+.05)/(lo+.05)).toFixed(2); };
  const b = el => { const r = el.getBoundingClientRect(); return {x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height)}; };
  const sheetBg = getComputedStyle(document.body).backgroundColor;
  return {
    url: location.href,
    scheme: getComputedStyle(document.documentElement).colorScheme,
    bodyScheme: getComputedStyle(document.body).colorScheme,
    metaScheme: (q('meta[name="color-scheme"]')||{}).content || null,
    themeColor: [...document.querySelectorAll('meta[name="theme-color"]')].map(m => (m.media||'-') + ':' + m.content),
    bodyBg: sheetBg,
    heroBg: cs(q('.bc-hero')).backgroundImage.slice(0,120),
    accentBar: cs(q('.bc-hero'), ':before') ? getComputedStyle(q('.bc-hero'), ':before').backgroundImage.slice(0,140) : null,
    logo: (() => { const i = q('.bc-logo'); return {box:b(i), natural:[i.naturalWidth,i.naturalHeight], bg:cs(i).backgroundColor, radius:cs(i).borderRadius}; })(),
    role: {color: cs(q('.bc-role')).color, bg: cs(q('.bc-role')).backgroundColor, border: cs(q('.bc-role')).borderColor},
    name: {text: q('.bc-name').textContent.trim(), color: cs(q('.bc-name')).color, fs: cs(q('.bc-name')).fontSize},
    courses: {color: cs(q('.bc-courses')).color, ratio: ratio(cs(q('.bc-courses')).color, sheetBg)},
    status: {color: cs(q('.bc-status')).color, bg: cs(q('.bc-status')).backgroundColor, border: cs(q('.bc-status')).borderColor},
    primary: {color: cs(q('.bc-primary')).color, bgImg: cs(q('.bc-primary')).backgroundImage.slice(0,130), box: b(q('.bc-primary'))},
    btn: (() => { const e = q('.bc-grid .bc-btn:not(.bc-primary)'); return {text:(e.textContent||'').replace(/\\s+/g,' ').trim().slice(0,20), color: cs(e).color, bg: cs(e).backgroundColor, border: cs(e).borderColor, ratio: ratio(cs(e).color, cs(e).backgroundColor)}; })(),
    btnSmall: (() => { const e = q('.bc-grid .bc-btn:not(.bc-primary) .tx small'); return {color: cs(e).color, ratio: ratio(cs(e).color, cs(e.closest('.bc-btn')).backgroundColor)}; })(),
    row: {dd: cs(q('.bc-row dd')).color, ddRatio: ratio(cs(q('.bc-row dd')).color, sheetBg), dt: cs(q('.bc-row dt')).color, dtRatio: ratio(cs(q('.bc-row dt')).color, sheetBg), strong: cs(q('.bc-row dd b')).color},
    foot: {color: cs(q('.bc-foot')).color, ratio: ratio(cs(q('.bc-foot')).color, sheetBg)},
    overflowX: document.documentElement.scrollWidth > window.innerWidth + 1,
    cardScroll: (() => { const c = q('#cardScreen'); return {clientH: c.clientHeight, scrollH: c.scrollHeight}; })(),
    forbidden: {name: (document.body.innerText.match(/신기섭/g)||[]).length, hobby: (document.body.innerText.match(/취미반/g)||[]).length},
    clipped: [...document.querySelectorAll('.bc-btn .tx, .bc-name, .bc-courses, .bc-row dd, .bc-role, .bc-status')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1).map(e => e.className + ':' + (e.textContent||'').trim().slice(0,20)),
    hitTargets: [...document.querySelectorAll('.bc-btn, .bc-qrbtn')].map(e => { const r = e.getBoundingClientRect(); return Math.round(Math.min(r.width, r.height)); })
  };
}"""

def run(mode):
    top = os.path.join(out, f'{tag}-{mode}-top.png')
    full = os.path.join(out, f'{tag}-{mode}.png')
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--font-render-hinting=none'])
        ctx = br.new_context(viewport={'width': 430, 'height': 932}, device_scale_factor=2,
                             color_scheme=mode, is_mobile=True, has_touch=True,
                             user_agent='Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('requestfailed', lambda r: errs.append('requestfailed: ' + r.url))
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(1500)
        info = pg.evaluate(EXTRACT)
        pg.screenshot(path=top)
        # QR 패널
        pg.click('#bcQrBtn')
        pg.wait_for_timeout(700)
        qr = pg.evaluate("""() => { const s=document.querySelector('#bcQr svg'); const p=document.querySelector('#bcQrPanel'); const c=document.querySelector('#bcQr');
            return {svg: !!s, svgW: s?Math.round(s.getBoundingClientRect().width):0, panelBg: getComputedStyle(p).backgroundColor, holderBg: getComputedStyle(c).backgroundColor,
                    inView: (()=>{const r=p.getBoundingClientRect(); return r.top>=0 && r.bottom<=window.innerHeight+1;})()}; }""")
        pg.screenshot(path=os.path.join(out, f'{tag}-{mode}-qr.png'))
        # 연락처 시트
        pg.click('#bcSave')
        pg.wait_for_timeout(700)
        sheet = pg.evaluate("""() => { const b=document.querySelector('#bcVcardSheet .bc-sheet-box'); const t=document.querySelector('#bcVcardTitle'); const d=document.querySelector('#bcVcardDesc');
            return {visible: !!b && b.getBoundingClientRect().height>0, bg: b?getComputedStyle(b).backgroundColor:null, titleColor: t?getComputedStyle(t).color:null, descColor: d?getComputedStyle(d).color:null}; }""")
        pg.screenshot(path=os.path.join(out, f'{tag}-{mode}-sheet.png'))
        pg.click('#bcVcardClose')
        pg.wait_for_timeout(300)
        # 전체 카드 한 장
        pg.add_style_tag(content='#cardScreen{position:static !important;height:auto !important;overflow:visible !important;}')
        pg.wait_for_timeout(400)
        pg.screenshot(path=full, full_page=True)
        br.close()
    return {'mode': mode, 'page': info, 'qr': qr, 'sheet': sheet, 'errors': errs,
            'shots': [os.path.basename(top), os.path.basename(full), os.path.basename(os.path.join(out, f'{tag}-{mode}-qr.png')), os.path.basename(os.path.join(out, f'{tag}-{mode}-sheet.png'))]}

res = [run('light'), run('dark')]
json.dump(res, open(os.path.join(out, f'{tag}-report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
