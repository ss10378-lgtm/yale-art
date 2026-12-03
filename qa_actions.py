# -*- coding: utf-8 -*-
"""카드 버튼 동작 QA — 연락처(.vcf)·명함 이미지 저장, 시트/토스트, 공유 폴백"""
import os, json, sys
os.environ['LD_LIBRARY_PATH'] = '/workspace/.pw/libs'
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/workspace/.pw'
from playwright.sync_api import sync_playwright

url = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else '/workspace/.tmp/ghpages'
res, errors = {}, []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    # 안드로이드 크롬 흉내 (navigator.share 없음 → 링크 복사 폴백 확인)
    ctx = b.new_context(viewport={'width': 430, 'height': 932}, accept_downloads=True,
                        permissions=['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    pg.goto(url, wait_until='load'); pg.wait_for_timeout(800)

    # 1) 연락처 저장
    with pg.expect_download() as d1:
        pg.click('#bcSave')
    dl = d1.value
    path = os.path.join(out, 'qa_vcard.vcf'); dl.save_as(path)
    res['vcard_name'] = dl.suggested_filename
    txt = open(path, encoding='utf-8').read()
    res['vcard_ok'] = txt.startswith('BEGIN:VCARD') and 'TEL;TYPE=WORK,VOICE:032-561-3501' in txt and 'END:VCARD' in txt
    res['vcard_has_card_url'] = 'ss10378-lgtm.github.io/yale-art/card.html' in txt
    res['vcard_folded'] = all(len(l.encode()) <= 76 for l in txt.split('\r\n'))
    pg.wait_for_timeout(400)
    res['vcard_sheet'] = pg.evaluate("() => document.getElementById('bcVcardSheet').classList.contains('on')")
    res['dbg_at_button'] = pg.evaluate("""() => { const b=document.getElementById('bcVcardDone'); const r=b.getBoundingClientRect(); const el=document.elementFromPoint(r.x+r.width/2, r.y+r.height/2); return {rect:[r.x,r.y,r.width,r.height], at: el? el.tagName+'#'+el.id+'.'+el.className : null, sheetOn: document.getElementById('bcVcardSheet').classList.contains('on')}; }""")
    pg.click('#bcVcardDone', timeout=5000); pg.wait_for_timeout(300)
    res['vcard_sheet_closed'] = pg.evaluate("() => document.getElementById('bcVcardSheet').classList.contains('on')")

    # 2) 명함 이미지 저장
    with pg.expect_download() as d2:
        pg.click('#bcImgSave')
    d2v = d2.value
    ipath = os.path.join(out, 'qa_card.jpg'); d2v.save_as(ipath)
    res['img_name'] = d2v.suggested_filename
    res['img_bytes'] = os.path.getsize(ipath)
    pg.wait_for_timeout(400)
    res['img_sheet'] = pg.evaluate("() => document.getElementById('bcImgSheet').classList.contains('on')")
    res['img_preview'] = pg.evaluate("() => { const i=document.getElementById('bcImgPreview'); return [i.complete, i.naturalWidth, i.naturalHeight]; }")
    pg.click('#bcImgDone'); pg.wait_for_timeout(300)

    # 3) 명함 공유 (navigator.share 없음 → 링크 복사 + 토스트)
    res['has_share'] = pg.evaluate("() => !!navigator.share")
    pg.click('#bcShare'); pg.wait_for_timeout(700)
    res['toast'] = pg.evaluate("() => { const t=document.getElementById('toast'); return [t.classList.contains('show'), t.textContent]; }")
    try:
        res['clipboard'] = pg.evaluate("() => navigator.clipboard.readText()")
    except Exception as e:
        res['clipboard'] = 'n/a ' + str(e)

    # 4) 전화번호 복사
    pg.click('#bcSave'); pg.wait_for_timeout(400)
    pg.click('#bcCopyTel'); pg.wait_for_timeout(500)
    try:
        res['clipboard_tel'] = pg.evaluate("() => navigator.clipboard.readText()")
    except Exception as e:
        res['clipboard_tel'] = 'n/a'

    pg.click('#bcVcardDone'); pg.wait_for_timeout(300)
    # 5) QR 토글 닫힘
    pg.click('#bcQrBtn'); pg.wait_for_timeout(500)
    pg.click('#bcQrBtn'); pg.wait_for_timeout(300)
    res['qr_closed'] = pg.evaluate("() => !document.getElementById('bcQrPanel').classList.contains('on')")
    b.close()

res['errors'] = errors
print(json.dumps(res, ensure_ascii=False, indent=2))
