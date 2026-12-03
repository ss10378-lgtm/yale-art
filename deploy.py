# -*- coding: utf-8 -*-
"""예일미술학원 카드 — GitHub Pages 배포 (저장소 생성 → push → Pages 활성화 → 라이브 확인)
사용: python3 deploy.py [repo]
  - 저장소가 이미 있으면 그대로 push 하고 Pages 를 확인/활성화합니다.
  - 저장소 생성 권한이 없으면(403) 어떤 단계에서 멈췄는지 알려 줍니다.
"""
import json, os, subprocess, sys, time, urllib.request, ssl

OWNER = 'ss10378-lgtm'
REPO = sys.argv[1] if len(sys.argv) > 1 else 'yale-art'
HERE = os.path.dirname(os.path.abspath(__file__))
URL = f'https://{OWNER}.github.io/{REPO}/card.html'


def run(cmd, **kw):
    return subprocess.run(cmd, shell=True, cwd=HERE, capture_output=True, text=True, **kw)


def api(method, path, data=None):
    cmd = f'gh api -X {method} {path}'
    for k, v in (data or {}).items():
        cmd += f' -f {k}={v}'
    r = run(cmd)
    return r.returncode, r.stdout.strip() or r.stderr.strip()


def http_code(url):
    ctx = ssl.create_default_context()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'qa'})
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f'ERR {e}'


def main():
    rc, out = run(f'gh repo view {OWNER}/{REPO} --json name,visibility,url')
    if rc != 0:
        print('[1] 저장소 없음 → 생성 시도')
        rc, out = run(f'gh repo create {REPO} --public --description "예일미술학원 모바일 전자명함"')
        print(out)
        if rc != 0:
            print('!! 저장소 생성 권한 없음 — 사용자가 github.com/new 에서 직접 만들어야 합니다.')
            sys.exit(2)
    print('[1] 저장소 확인:', out)

    if not os.path.isdir(os.path.join(HERE, '.git')):
        print('[2] git init:', run('git init -b main')[1])
        run('git config user.name "Yeil Art"')  # 공개 저장소 — 개인 성함 대신 학원명
        run('git config user.email "ss10378-lgtm@users.noreply.github.com"')
        print(run('git add -A')[1])
        print(run('git commit -m "예일미술학원 모바일 전자명함 (GitHub Pages)"')[1])
    if run(f'git remote get-url origin').returncode != 0:
        print('[2] remote add:', run(f'git remote add origin https://github.com/{OWNER}/{REPO}.git')[1])
    print('[3] push:', run('git push -u origin main 2>&1')[1])

    rc, out = api('GET', f'repos/{OWNER}/{REPO}/pages')
    if rc != 0:
        print('[4] Pages 활성화 시도')
        rc, out = api('POST', f'repos/{OWNER}/{REPO}/pages', {'source[branch]': 'main', 'source[path]': '/'})
        print(out)
        if rc != 0:
            print('!! Pages 활성화 실패 — GitHub 설정에서 직접 켜야 합니다(Settings → Pages → Deploy from a branch → main / (root)).')
            sys.exit(3)
    else:
        print('[4] Pages 이미 활성화:', out)

    print('[5] 라이브 대기:', URL)
    for i in range(40):
        code = http_code(URL)
        print(f'    {i*10:3d}s → {code}')
        if code == 200:
            print('OK', URL)
            return
        time.sleep(10)
    print('!! 200 확인 실패 — Pages 빌드 상태 확인 필요')


if __name__ == '__main__':
    main()
