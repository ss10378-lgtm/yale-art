# -*- coding: utf-8 -*-
"""
예일미술학원 모바일 전자명함 — GitHub Pages 독립 사이트 빌더
원본: 청라예일미술학원-관리/예일미술학원_전자_입학원서.html 의 ?card=1 화면(카드 CSS + .bcard 마크업)
출력: card.html, assets/* (GitHub Pages 루트)

주의: index.html 은 이 스크립트가 만들지 않는다. index.html 은 AI 검색·SEO 용
공식 소개 페이지로 따로 관리한다(2026-12-06 개편). 이 스크립트를 돌리면
card.html 만 다시 쓴다.
"""
import os, re, shutil, sys

BASE = os.environ.get('YALE_BASE', '/workspace/청라예일미술학원-관리')   # 청라예일미술학원-관리
SRC = os.path.join(BASE, '예일미술학원_전자_입학원서.html')
OUT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://ss10378-lgtm.github.io/yale-art'
CARD_URL = SITE + '/card.html'
# 링크 미리보기(카카오톡·문자)용 가로형 이미지 1200x630 — assets/og-card.jpg
# (명함 저장 버튼이 쓰는 세로형 assets/card.jpg와는 별개. make_og_card.py 로 생성)
# ?v= 는 카카오톡·문자 미리보기 캐시 초기화용. 이미지를 새로 올렸을 때만 숫자를 올린다.
OG_IMG = SITE + '/assets/og-card.jpg?v=5'
OG_IMG_W, OG_IMG_H = 1200, 630

src = open(SRC, encoding='utf-8').read()

# ---------- 1) 카드 CSS ----------
i = src.find('/* ---------------- 모바일 전자 명함')
j = src.find('/* =========================================================\n     태블릿·PC 화면용 확대', i)
if i < 0 or j < 0:
    sys.exit('카드 CSS 블록을 찾지 못했습니다')
card_css = src[i:j]
# 화면 표시 전용 규칙 중 카드와 무관한 body.gated 규칙은 그대로 두어도 무해하나, 게이트 클래스가 없으므로 제거
card_css = card_css.replace('body.card-mode .gate{display:none !important;}\n', '')
card_css = card_css.replace('body.card-mode .app{visibility:hidden !important;}\n', '')

# ---------- 2) 카드 마크업 ----------
k = src.find('<div class="bcard" id="cardScreen"')
l = src.find('<div class="app" id="app">', k)
if k < 0 or l < 0:
    sys.exit('카드 마크업을 찾지 못했습니다')
card_html = src[k:l].rstrip()
card_html = card_html.replace('aria-hidden="true"', 'aria-hidden="false"')
assert card_html.count('bc-logo') >= 1

# ---------- 3) 페이지 ----------
TOAST_CSS = """
  /* toast (원본 앱과 동일 톤) */
  #toast{position:fixed;left:50%;bottom:26px;transform:translate(-50%,14px);z-index:200;max-width:min(92vw,520px);
         background:rgba(24,34,46,.95);color:#fff;font-size:13.5px;line-height:1.5;padding:13px 18px;border-radius:12px;
         box-shadow:0 12px 30px rgba(0,0,0,.26);opacity:0;pointer-events:none;transition:opacity .18s,transform .18s;text-align:center;
         font-family:inherit;letter-spacing:-.01em;}
  #toast.show{opacity:1;transform:translate(-50%,0);}
"""

BASE_CSS = """
  *,*:before,*:after{box-sizing:border-box;}
  html{-webkit-text-size-adjust:100%;}
  body{margin:0;background:#F6F4EF;color:#1F2B3C;
       font-family:"Pretendard","Apple SD Gothic Neo","Malgun Gothic","맑은 고딕","Noto Sans KR",-apple-system,BlinkMacSystemFont,sans-serif;
       -webkit-font-smoothing:antialiased;}
  img{border:0;}
  button{font-family:inherit;}
  a{color:inherit;}
"""

JS = r"""
(function(){
  'use strict';
  var CARD_URL = '__CARD_URL__';
  var BCARD_IMG_NAME = '예일미술학원_모바일명함.jpg';
  var BCARD_IMG = 'assets/card.jpg';
  var toastTimer = null;

  function $(sel){ return document.querySelector(sel); }
  function toast(msg, opts){
    opts = opts || {};
    var t = $('#toast');
    if(!t) return;
    t.innerHTML = msg;
    t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ t.classList.remove('show'); }, opts.duration || 3400);
  }

  /* ---------- QR ---------- */
  function makeQrSvg(text, px, color){
    var dark = color || '#1e2f43';
    var qr = qrcode(0, 'M');
    try{ qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8']; }catch(e){}
    qr.addData(text);
    qr.make();
    var n = qr.getModuleCount(), q = 4, dim = n + q*2, d = '';
    for(var r=0; r<n; r++){
      var c = 0;
      while(c < n){
        if(qr.isDark(r,c)){
          var s = c;
          while(c < n && qr.isDark(r,c)) c++;
          d += 'M' + (s+q) + ' ' + (r+q) + 'h' + (c-s) + 'v1h-' + (c-s) + 'z';
        } else { c++; }
      }
    }
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+dim+' '+dim+'" width="'+px+'" height="'+px+'" shape-rendering="crispEdges" role="img" aria-label="모바일 명함 QR코드">'+
           '<rect width="'+dim+'" height="'+dim+'" fill="#ffffff"/><path d="'+d+'" fill="'+dark+'"/></svg>';
  }
  function toggleCardQr(){
    var p = document.getElementById('bcQrPanel');
    var b = document.getElementById('bcQrBtn');
    if(!p) return;
    var on = p.classList.toggle('on');
    if(b) b.setAttribute('aria-expanded', on ? 'true' : 'false');
    if(on && !p.getAttribute('data-drawn')){
      try{
        document.getElementById('bcQr').innerHTML = makeQrSvg(CARD_URL, 250, '#162A45');
        p.setAttribute('data-drawn', '1');
      }catch(e){}
    }
    if(on){ try{ p.scrollIntoView({behavior:'smooth', block:'center'}); }catch(e){ try{ p.scrollIntoView(); }catch(e2){} } }
  }

  /* ---------- vCard 3.0 ---------- */
  function vcardFold(line){
    var out = [], cur = '', bytes = 0;
    for(var i=0; i<line.length; i++){
      var ch = line.charAt(i), n = 1;
      try{ n = unescape(encodeURIComponent(ch)).length; }catch(e){ n = ch.length; }
      if(bytes + n > 73){ out.push(cur); cur = ' '; bytes = 1; }
      cur += ch; bytes += n;
    }
    out.push(cur);
    return out.join('\r\n');
  }
  function vcardText(){
    var lines = [
      'BEGIN:VCARD',
      'VERSION:3.0',
      'N:예일미술학원;;;;',
      'FN:예일미술학원',
      'ORG:예일미술학원',
      'TITLE:원장',
      'TEL;TYPE=WORK,VOICE:032-561-3501',
      'TEL;TYPE=CELL,VOICE:010-5283-6849',
      'EMAIL;TYPE=INTERNET:s10378@naver.com',
      'URL:' + CARD_URL,
      'ADR;TYPE=WORK:;;인천광역시 서해구 청라커낼로288번길 10, 902호 더스페이스타워;인천광역시;서해구;22762;대한민국',
      'NOTE:미대입시 · 예고·예중 · 초등 심화',
      'END:VCARD'
    ];
    return lines.map(vcardFold).join('\r\n') + '\r\n';
  }
  function downloadVcard(){
    var name = '예일미술학원.vcf';
    var text = vcardText();
    var ok = false;
    try{
      var blob = new Blob([text], {type:'text/vcard;charset=utf-8'});
      var a = document.createElement('a');
      var url;
      if(window.navigator && window.navigator.msSaveOrOpenBlob){ window.navigator.msSaveOrOpenBlob(blob, name); ok = true; }
      else{
        url = URL.createObjectURL(blob);
        a.href = url; a.download = name; a.rel = 'noopener'; a.style.display = 'none';
        document.body.appendChild(a); a.click(); ok = true;
        setTimeout(function(){ try{ a.parentNode.removeChild(a); }catch(e){} try{ URL.revokeObjectURL(url); }catch(e){} }, 20000);
      }
    }catch(e){
      try{
        var a2 = document.createElement('a');
        a2.href = 'data:text/vcard;charset=utf-8,' + encodeURIComponent(text);
        a2.download = name; a2.style.display = 'none'; document.body.appendChild(a2); a2.click();
        setTimeout(function(){ try{ a2.parentNode.removeChild(a2); }catch(e2){} }, 1500);
        ok = true;
      }catch(e2){ ok = false; }
    }
    bcShowVcardSheet(ok);
  }

  /* ---------- 하단 안내 시트 ---------- */
  function bcShowSheet(id, on){
    var el = document.getElementById(id);
    if(!el) return;
    if(on) el.classList.add('on'); else el.classList.remove('on');
  }

  /* ---------- 실시간 운영 상태 (KST) ---------- */
  var bcStatusTimer = null;
  function bcStatusNow(){
    var now = new Date(), h = now.getHours(), m = now.getMinutes(), day = now.getDay();
    try{
      var parts = new Intl.DateTimeFormat('en-US', {timeZone:'Asia/Seoul', hour:'2-digit', minute:'2-digit', weekday:'short', hour12:false}).formatToParts(now);
      var map = {}; parts.forEach(function(p){ map[p.type] = p.value; });
      h = parseInt(map.hour, 10) % 24; m = parseInt(map.minute, 10);
      var wd = {Sun:0, Mon:1, Tue:2, Wed:3, Thu:4, Fri:5, Sat:6};
      if(typeof wd[map.weekday] === 'number') day = wd[map.weekday];
    }catch(e){}
    var mins = h * 60 + m;
    if(day >= 1 && day <= 5 && mins >= 840 && mins < 1320)
      return {state:'open', text:'지금 상담·수업 중 · 평일 14:00~22:00'};
    if(day === 6 && mins >= 600 && mins < 780)
      return {state:'open', text:'토요일 수업 중 · 10:00~13:00'};
    return {state:'closed', text:'지금은 운영시간 외 · 평일 14:00~22:00'};
  }
  function bcPaintStatus(){
    var box = document.getElementById('bcStatus');
    var txt = document.getElementById('bcStatusText');
    if(!box || !txt) return;
    var s = bcStatusNow();
    box.setAttribute('data-state', s.state);
    txt.textContent = s.text;
  }
  function bcStartStatus(){
    bcPaintStatus();
    if(bcStatusTimer) return;
    bcStatusTimer = setInterval(bcPaintStatus, 60000);
    document.addEventListener('visibilitychange', function(){ if(!document.hidden) bcPaintStatus(); });
  }

  /* ---------- 명함 이미지 저장 ---------- */
  function bcImgSrc(){ return BCARD_IMG; }
  function bcDownloadCardImage(){
    var ok = false;
    try{
      var a = document.createElement('a');
      a.href = bcImgSrc(); a.download = BCARD_IMG_NAME; a.rel = 'noopener'; a.style.display = 'none';
      document.body.appendChild(a); a.click(); ok = true;
      setTimeout(function(){ try{ a.parentNode.removeChild(a); }catch(e){} }, 4000);
    }catch(e){ ok = false; }
    return ok;
  }
  function bcShowImgSheet(ok){
    var t = document.getElementById('bcImgTitle'), d = document.getElementById('bcImgDesc');
    if(t) t.textContent = ok ? '명함 이미지를 저장했어요' : '위 이미지를 길게 눌러 저장해 주세요';
    if(d) d.innerHTML = ok
      ? '사진첩(다운로드 폴더)에서 <b>예일미술학원_모바일명함.jpg</b>를 확인해 주세요. 안 보이면 위 이미지를 <b>길게 눌러 ‘이미지 저장’</b>을 선택하세요.'
      : '브라우저가 자동 저장을 막았습니다. 위 명함 이미지를 <b>길게 눌러 ‘이미지 저장’</b>을 선택해 주세요.';
    bcShowSheet('bcImgSheet', true);
  }
  function bcShowVcardSheet(ok){
    var t = document.getElementById('bcVcardTitle'), d = document.getElementById('bcVcardDesc');
    if(t) t.textContent = ok ? '연락처 파일을 저장했어요' : '연락처를 직접 저장해 주세요';
    if(d) d.innerHTML = ok
      ? '다운로드 목록에서 <b>예일미술학원.vcf</b>를 눌러 <b>‘연락처로 열기’</b>를 선택해 주세요.'
      : '자동 저장이 막혔습니다. 아래 <b>전화번호 복사</b>로 번호를 저장해 주세요.';
    bcShowSheet('bcVcardSheet', true);
  }

  /* ---------- 복사·공유 ---------- */
  function bcCopyText(text, msg){
    function done(){ toast(msg || '복사했습니다.', {duration:2600}); }
    try{
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(done, function(){ bcCopyFallback(text, done); });
        return;
      }
    }catch(e){}
    bcCopyFallback(text, done);
  }
  function bcCopyFallback(text, done){
    try{
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly','');
      ta.style.cssText = 'position:fixed;top:-1000px;left:-1000px;opacity:0;';
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      if(ok) done(); else toast('복사가 막혔습니다. 길게 눌러 복사해 주세요.', {duration:3200});
    }catch(e){ toast('복사가 막혔습니다. 길게 눌러 복사해 주세요.', {duration:3200}); }
  }
  function bcShareCard(){
    var data = {
      title: '예일미술학원 모바일 명함',
      text: '청라예일미술학원 · 미대입시 · 예고·예중 · 초등 심화 · 032-561-3501',
      url: CARD_URL
    };
    if(navigator.share){
      try{
        navigator.share(data).then(function(){}, function(err){
          if(err && err.name === 'AbortError') return;
          bcCopyText(CARD_URL, '명함 링크를 복사했습니다. 붙여넣기로 보내 주세요.');
        });
        return;
      }catch(e){}
    }
    bcCopyText(CARD_URL, '명함 링크를 복사했습니다. 붙여넣기로 보내 주세요.');
  }

  /* ---------- 시작 ---------- */
  function start(){
    document.body.classList.add('card-mode');
    var scr = document.getElementById('cardScreen');
    if(scr) scr.setAttribute('aria-hidden','false');

    var s = document.getElementById('bcSave');
    if(s) s.addEventListener('click', downloadVcard);
    var q = document.getElementById('bcQrBtn');
    if(q) q.addEventListener('click', toggleCardQr);
    var ib = document.getElementById('bcImgSave');
    if(ib) ib.addEventListener('click', function(){ bcShowImgSheet(bcDownloadCardImage()); });
    var sb = document.getElementById('bcShare');
    if(sb) sb.addEventListener('click', bcShareCard);
    var pv = document.getElementById('bcImgPreview');
    if(pv) pv.src = bcImgSrc();
    var op = document.getElementById('bcImgOpen');
    if(op) op.href = bcImgSrc();
    ['bcVcardClose','bcVcardDone'].forEach(function(id){
      var b = document.getElementById(id); if(b) b.addEventListener('click', function(){ bcShowSheet('bcVcardSheet', false); });
    });
    ['bcImgClose','bcImgDone'].forEach(function(id){
      var b = document.getElementById(id); if(b) b.addEventListener('click', function(){ bcShowSheet('bcImgSheet', false); });
    });
    var ct = document.getElementById('bcCopyTel');
    if(ct) ct.addEventListener('click', function(){ bcCopyText('032-561-3501', '전화번호 032-561-3501을 복사했습니다.'); });

    bcStartStatus();
  }

  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
"""
JS = JS.replace('__CARD_URL__', CARD_URL)

PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>예일미술학원 모바일 명함</title>
<meta name="description" content="청라예일미술학원 · 좋은그림 좋은결과 · 원장직강 개인별 밀착케어 수업 · 미대입시 · 예고·예중 · 초등 심화 · 032-561-3501">
<link rel="canonical" href="__CARD_URL__">
<meta name="theme-color" content="#F6F4EF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0E1726" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<meta name="format-detection" content="telephone=yes">
<link rel="icon" type="image/png" href="assets/logo.png">
<link rel="apple-touch-icon" href="assets/logo.png">

<!-- 카카오톡·문자 링크 미리보기 -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="예일미술학원">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="예일미술학원 모바일 명함">
<meta property="og:description" content="좋은그림 좋은결과 · 원장직강 개인별 밀착케어 수업 | 미대입시 · 예고·예중 · 초등 심화 · 032-561-3501">
<meta property="og:url" content="__CARD_URL__">
<meta property="og:image" content="__OG_IMG__">
<meta property="og:image:secure_url" content="__OG_IMG__">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="__OG_IMG_W__">
<meta property="og:image:height" content="__OG_IMG_H__">
<meta property="og:image:alt" content="예일미술학원 모바일 명함">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="예일미술학원 모바일 명함">
<meta name="twitter:description" content="좋은그림 좋은결과 · 원장직강 개인별 밀착케어 수업 | 032-561-3501">
<meta name="twitter:image" content="__OG_IMG__">

<style>
__BASE_CSS__
__CARD_CSS__
__TOAST_CSS__
</style>
</head>
<body class="card-mode">
__CARD_HTML__

<div id="toast" role="status" aria-live="polite"></div>

<script src="assets/qrcode.min.js"></script>
<script>
__JS__
</script>
</body>
</html>
"""

page = (PAGE
        .replace('__BASE_CSS__', BASE_CSS)
        .replace('__CARD_CSS__', card_css)
        .replace('__TOAST_CSS__', TOAST_CSS)
        .replace('__CARD_HTML__', card_html)
        .replace('__JS__', JS)
        .replace('__OG_IMG__', OG_IMG)
        .replace('__OG_IMG_W__', str(OG_IMG_W))
        .replace('__OG_IMG_H__', str(OG_IMG_H))
        .replace('__CARD_URL__', CARD_URL))

open(os.path.join(OUT, 'card.html'), 'w', encoding='utf-8').write(page)
# index.html 은 AI 검색 최적화 공식 소개 페이지로 별도 관리한다 — 덮어쓰지 않는다.
open(os.path.join(OUT, '.nojekyll'), 'w', encoding='utf-8').write('')

# ---------- assets ----------
A = os.path.join(OUT, 'assets')
os.makedirs(A, exist_ok=True)
shutil.copyfile(os.path.join(BASE, '예일미술학원_모바일명함_전송용.jpg'), os.path.join(A, 'card.jpg'))
shutil.copyfile(os.path.join(BASE, '예일미술학원_모바일명함_전송용.jpg'), os.path.join(A, '예일미술학원_모바일명함.jpg'))
shutil.copyfile(os.path.join(BASE, '명함작업/assets/new_tile_navy_mark_512_opt.png'), os.path.join(A, 'logo.png'))
shutil.copyfile(os.path.join(BASE, '명함작업/assets/new_lock_white_w760_opt.png'), os.path.join(A, 'logo-lockup.png'))
shutil.copyfile(os.path.join(BASE, '.build', 'qrcode.min.js'), os.path.join(A, 'qrcode.min.js'))

print('card.html:', len(page), 'chars (index.html 은 그대로 둠)')
print('CARD_URL:', CARD_URL)
for f in ['예일미술학원', '취미반', '기초디자인']:
    print('금지어', f, page.count(f))
