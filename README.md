# 예일미술학원 모바일 전자명함 (GitHub Pages)

상담·소개용 **모바일 명함** 한 장을 GitHub Pages에서 그대로 여는 독립 사이트입니다.
Google Apps Script 안내 띠 없이 열리고, 카카오톡·문자로 링크를 보내면 미리보기 카드가 뜹니다.

- 주소: https://ss10378-lgtm.github.io/yale-art/card.html
- 공식 소개 페이지: https://ss10378-lgtm.github.io/yale-art/ (index.html)

## 구성

| 파일 | 내용 |
|---|---|
| `card.html` | 명함 화면 (전부 한 파일: CSS·JS 내장) |
| `index.html` | **공식 소개 페이지** — 청라 미대입시·예고·예중·초등 심화 (GEO/SEO, 구조화 데이터 `EducationalOrganization`+`FAQPage`). `build_site.py`가 만들지 않으므로 직접 고친다 |
| `robots.txt` / `sitemap.xml` | 검색·AI 크롤러 허용 및 색인용 (루트·card.html) |
| `assets/og-home.jpg` | 소개 페이지 링크 미리보기 1200×630 — `make_og_home.py`로 생성 |
| `assets/card.jpg` | 명함 이미지 960×1200 — `og:image`(카톡 미리보기) + `명함 이미지 저장` 버튼이 내려주는 파일 |
| `assets/logo.png` | 학원 로고 (파비콘·홈화면 아이콘) — 딥네이비 타일 위 새 `Goodesign 예일미술학원` 마크 |
| `assets/logo-lockup.png` | 새 로고 가로형 락업(흰 글씨 원본) — 딥네이비 배지 위에서 사용 |
| `assets/qrcode.min.js` | QR 생성기 (qrcode-generator, MIT) |
| `build_site.py` | 원본 `예일미술학원_전자_입학원서.html`의 `?card=1` 화면에서 이 사이트를 다시 만드는 스크립트 |
| `deploy.py` | 저장소 push → GitHub Pages 활성화 → 라이브 200 확인 |
| `qa_card.py`, `qa_actions.py` | 라이브/로컬 화면·버튼 검증 (Playwright) |
| `qa_home.py` | 소개 페이지 검증 — PC 1440·모바일 430 스크린샷, 구조화 데이터·금지어·넘침 점검 |

## 검색·AI 색인 (2026-12-06 신청)

- Google Search Console 속성 `https://ss10378-lgtm.github.io/yale-art/` — 인증 파일 `googlebc4065b369ca2600.html`(2026-12-06 추가, 지우면 소유권 확인이 해제될 수 있음). 소개 페이지·card.html 색인 생성 요청, `sitemap.xml` 제출.
- Bing Webmaster Tools — Google 계정 로그인 후 Search Console에서 사이트 가져오기(Import)로 등록, 두 URL 색인 요청.
- IndexNow — 키 파일 `e6d289d3348417cffde2c1a110045a4b.txt`(파일명=키). `api.indexnow.org` 제출 완료.
- 옛 구글 사이트 소개 페이지(https://sites.google.com/view/cheongna-yale-art/)가 남아 있어, canonical·sameAs는 GitHub Pages 소개 페이지를 기준으로 두었다.
| `assets/예일미술학원_모바일명함.jpg` | `card.jpg`와 같은 파일의 한글 이름 사본(직접 링크·다운로드용) |

## 화면에 있는 것

딥네이비 히어로 + 새 로고(흰 글씨 원본 색 그대로) · `좋은그림 좋은결과` 배지 · `원장직강 개인별 밀착케어 수업` · `미대입시 · 예고·예중 · 초등 심화` · 실시간 운영상태 뱃지(KST 기준 자동) ·
학원 전화 / 연락처 저장(.vcf) / 명함 이미지 저장 / 원장 직통 / 지도 길찾기 / 네이버 블로그 / 명함 공유 / 주소·운영시간·이메일 / `이 명함 QR 크게 보기`.

## 고치려면

1. 원본 `청라예일미술학원-관리/예일미술학원_전자_입학원서.html`의 `?card=1` 화면을 수정한다.
2. `python3 build_site.py` — `card.html`만 다시 만들어진다 (index.html 은 건드리지 않는다).
3. `python3 deploy.py` — push하고 라이브를 확인한다.
   (`git add -A && git commit -m "..." && git push` 후 1~2분 뒤 GitHub Pages가 갱신된다.)

소개 페이지(`index.html`)는 따로 고친다. 로고·색은 `assets/logo.png`와 딥네이비 `#132038` / 골드 `#C59B5F`·`#E3C88B` / 아이보리 `#FAF8F3`·`#F6F4EF`를 쓴다.

주소(`card.html`)를 바꾸지 않는 한, 이미 배포한 QR·OG 이미지·데스크 스탠드는 그대로 쓸 수 있다.
주소를 바꾸면 `build_site.py`의 `SITE`, 데스크 스탠드의 QR(`명함작업/render_stand_ghpages.py`)도 함께 바꿔야 한다.

## 주의

- 이 저장소는 **공개**다. 개인 성함·개인 휴대폰 번호를 넣지 않는다(현재 `신기섭` 0건, 학원 대표번호·원장 직통만 사용).
- 전자 입학원서(PIN 8931)와 수강안내(`?guide=elem|mid|high`)는 기존 Google Apps Script 웹앱에 그대로 있다. 이 저장소에는 넣지 않는다.
