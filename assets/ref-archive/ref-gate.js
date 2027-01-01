/* 청라예일미술학원 실기 참고자료 — 재원생 인증 게이트 (2027-01-02)
   - 페이지를 열 때마다 서버(ref_auth_check)에 즉시 재검증한다.
     → 퇴원 처리된 학생은 다음 접속 때 바로 차단된다.
   - HTML 안에 학생 명단·전화번호·PIN을 담지 않는다.
     이 기기의 localStorage에는 "이름 + 확인 번호"만(인코딩) 저장한다.
   - 게이트를 통과하기 전에는 <html class="ref-lock"> + 인라인 critical CSS로 본문을 숨긴다. */
(function () {
  'use strict';

  var API = 'https://script.google.com/macros/s/AKfycbxtNiCuI7UDh_B_kTl5uxq9ghlHMUmCXYKp6aClQC0KONrONQpdLEjShqGtwYI2QVlG/exec';
  var LS_KEY = 'yeil.ref.gate.v1';
  var TIMEOUT_MS = 20000;
  var docEl = document.documentElement;
  var state = { gate: null, form: null, name: null, pin: null, btn: null, msg: null, busy: false };

  function b64e(s) { try { return btoa(unescape(encodeURIComponent(s))); } catch (e) { return ''; } }
  function b64d(s) { try { return decodeURIComponent(escape(atob(s))); } catch (e) { return ''; } }
  function loadSaved() {
    try {
      var raw = localStorage.getItem(LS_KEY);
      if (!raw) return null;
      var o = JSON.parse(b64d(raw) || 'null');
      if (!o || typeof o.n !== 'string' || typeof o.p !== 'string' || !o.p) return null;
      return { n: o.n, p: o.p };
    } catch (e) { return null; }
  }
  function saveSaved(cred) {
    try { localStorage.setItem(LS_KEY, b64e(JSON.stringify({ n: cred.n, p: cred.p }))); } catch (e) {}
  }
  function clearSaved() {
    try { localStorage.removeItem(LS_KEY); } catch (e) {}
  }

  /* 서버 인증 확인 (POST text/plain JSON — attendance.html 과 같은 호출 방식) */
  function apiCheck(name, pin, done) {
    var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) { try { ctrl.abort(); } catch (e) {} } }, TIMEOUT_MS);
    var opts = {
      method: 'POST',
      cache: 'no-store',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify({ att: 1, action: 'ref_auth_check', name: name, pin: pin })
    };
    if (ctrl) opts.signal = ctrl.signal;
    fetch(API, opts).then(function (r) { return r.json(); }).then(function (j) {
      clearTimeout(timer);
      done(null, j || {});
    }).catch(function (err) {
      clearTimeout(timer);
      done(err || new Error('network'));
    });
  }

  function setMsg(text, kind) {
    if (!state.msg) return;
    state.msg.textContent = text || '';
    state.msg.className = 'rg-msg' + (kind === 'info' ? ' info' : '');
  }

  function setBusy(busy, label) {
    state.busy = !!busy;
    state.name.disabled = state.busy;
    state.pin.disabled = state.busy;
    state.btn.disabled = state.busy;
    state.btn.textContent = '';
    if (state.busy) {
      var sp = document.createElement('span');
      sp.className = 'rg-spin';
      sp.setAttribute('aria-hidden', 'true');
      state.btn.appendChild(sp);
      state.btn.appendChild(document.createTextNode(label || '확인 중…'));
    } else {
      state.btn.textContent = '입장하기';
    }
  }

  function showLogout() {
    if (document.getElementById('refLogout')) return;
    var b = document.createElement('button');
    b.id = 'refLogout';
    b.type = 'button';
    b.textContent = '🔒 로그아웃';
    b.title = '로그아웃하고 잠금 화면으로 돌아갑니다';
    b.setAttribute('aria-label', '로그아웃');
    b.addEventListener('click', function () {
      clearSaved();
      try { location.reload(); } catch (e) {}
    });
    document.body.appendChild(b);
  }

  function unlock() {
    docEl.classList.remove('ref-lock');
    docEl.classList.add('ref-unlocked');
    if (state.gate) {
      state.gate.style.display = 'none';
      state.gate.setAttribute('aria-hidden', 'true');
    }
    showLogout();
  }

  function clearForCode(code) {
    /* 새 번호를 다시 받아야 하는 경우에만 저장값 삭제 (throttle/error 는 유지) */
    if (['invalid', 'need_name', 'need_pin', 'withdrawn', 'nocred'].indexOf(code) >= 0) clearSaved();
  }

  function buildGate() {
    var g = document.createElement('div');
    g.id = 'refGate';
    g.setAttribute('role', 'dialog');
    g.setAttribute('aria-modal', 'true');
    g.setAttribute('aria-label', '재원생 인증');
    g.innerHTML =
      '<div class="rg-card">' +
        '<img class="rg-logo" src="assets/logo-lockup.png" alt="예일미술학원">' +
        '<div class="rg-kick">청라예일미술학원 · 재원생 전용</div>' +
        '<h1>실기 참고자료실</h1>' +
        '<p class="rg-sub">재원 중인 학생만 열람할 수 있어요.<br>학생 이름과 확인 번호를 입력해 주세요.</p>' +
        '<form id="rgForm" novalidate autocomplete="off">' +
          '<label class="rg-field" for="rgName"><span class="rg-label">학생 이름</span>' +
            '<input id="rgName" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="이름 (원장님은 비워 두세요)"></label>' +
          '<label class="rg-field" for="rgPin"><span class="rg-label">확인 번호</span>' +
            '<input id="rgPin" type="text" inputmode="numeric" autocomplete="off" maxlength="12" placeholder="휴대폰 뒷4자리 또는 열람코드"></label>' +
          '<button class="rg-btn" id="rgSubmit" type="submit">입장하기</button>' +
        '</form>' +
        '<p class="rg-msg" id="rgMsg" role="alert" aria-live="assertive"></p>' +
        '<p class="rg-hint"><b>확인 번호</b>는 학원에 등록된 휴대폰 번호 뒷자리 4자리 또는 학원에서 안내받은 열람코드(6자리)입니다.<br>원장님은 원장님 PIN을 입력하세요.</p>' +
      '</div>';
    document.body.appendChild(g);
    state.gate = g;
    state.form = g.querySelector('#rgForm');
    state.name = g.querySelector('#rgName');
    state.pin = g.querySelector('#rgPin');
    state.btn = g.querySelector('#rgSubmit');
    state.msg = g.querySelector('#rgMsg');
    state.form.addEventListener('submit', function (e) { e.preventDefault(); onSubmit(); });
  }

  function onSubmit() {
    if (state.busy) return;
    var name = state.name.value.trim();
    var pin = state.pin.value.trim();
    if (!pin) {
      setMsg('확인 번호를 입력해 주세요.', 'err');
      try { state.pin.focus(); } catch (e) {}
      return;
    }
    setMsg('', '');
    setBusy(true, '확인 중…');
    apiCheck(name, pin, function (err, j) {
      if (err) {
        setBusy(false);
        setMsg('연결이 잠시 불안정해요. 다시 시도해 주세요.', 'err');
        return;
      }
      if (j.ok) {
        var cred = { n: (j.role === 'admin') ? '' : name, p: pin };
        saveSaved(cred);
        setBusy(false);
        setMsg('', '');
        unlock();
        return;
      }
      var code = j.code || '';
      clearForCode(code);
      setBusy(false);
      if (code === 'withdrawn' || code === 'invalid' || code === 'nocred') state.pin.value = '';
      setMsg(j.message || '이름 또는 확인 번호가 맞지 않아요. 다시 확인해 주세요.', 'err');
      try { state.pin.focus(); } catch (e) {}
    });
  }

  /* 저장해 둔 이름·확인 번호로 매번 서버 재검증 (퇴원 즉시 차단) */
  function revalidate(cred) {
    state.name.value = cred.n || '';
    state.pin.value = cred.p || '';
    setMsg('이전에 인증한 기기예요. 재원 상태를 확인하고 있어요…', 'info');
    setBusy(true, '재원 확인 중…');
    apiCheck(cred.n, cred.p, function (err, j) {
      if (err) {
        setBusy(false);
        setMsg('연결이 잠시 불안정해요. 입장하기를 눌러 다시 시도해 주세요.', 'err');
        return;
      }
      if (j.ok) {
        setBusy(false);
        setMsg('', '');
        unlock();
        return;
      }
      var code = j.code || '';
      clearForCode(code);
      setBusy(false);
      if (code !== 'throttle') state.pin.value = '';
      setMsg(j.message || '다시 인증해 주세요.', 'err');
      try { state.pin.focus(); } catch (e) {}
    });
  }

  function init() {
    if (!document.body || document.getElementById('refGate')) return;
    buildGate();
    var saved = loadSaved();
    if (saved) revalidate(saved);
    else setMsg('', '');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
