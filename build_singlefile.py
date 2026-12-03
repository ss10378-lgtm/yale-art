# -*- coding: utf-8 -*-
"""card.html 을 파일 하나로 — 미리보기/백업용 단일 HTML (이미지·QR 라이브러리 내장)"""
import base64, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
html = open(os.path.join(HERE, 'card.html'), encoding='utf-8').read()

qr = open(os.path.join(HERE, 'assets', 'qrcode.min.js'), encoding='utf-8').read()
img = base64.b64encode(open(os.path.join(HERE, 'assets', 'card.jpg'), 'rb').read()).decode()
data_uri = 'data:image/jpeg;base64,' + img

html = html.replace('<script src="assets/qrcode.min.js"></script>',
                    '<script>\n' + qr + '\n</script>')
html = html.replace("var BCARD_IMG = 'assets/card.jpg';",
                    "var BCARD_IMG = '" + data_uri + "';")
# 파비콘·아이콘 링크는 파일 하나에선 생략 (로고 원본 300KB 중복 방지)
html = re.sub(r'\n<link rel="icon"[^>]*>', '', html)
html = re.sub(r'\n<link rel="apple-touch-icon"[^>]*>', '', html)

out = os.path.join(BASE, '예일미술학원_모바일명함_단일파일.html')
open(out, 'w', encoding='utf-8').write(html)
print(out, os.path.getsize(out), 'bytes')
print('assets 참조 남음:', re.findall(r'assets/[A-Za-z0-9_.-]+', html))
