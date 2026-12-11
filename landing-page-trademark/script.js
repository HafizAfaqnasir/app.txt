/* Orakser trademark landing page */
(function () {
  'use strict';

  var WA_NUMBER = '923000091881';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('js');

  function waLink(text) {
    return 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(text);
  }
  function validPhone(v) {
    var d = String(v).replace(/[^\d+]/g, '');
    return /^(\+?92|0)?3\d{9}$/.test(d);
  }
  function clean(v) { return String(v || '').trim().replace(/\s+/g, ' '); }

  /* ---------- Header: border on scroll, hide on scroll down ---------- */
  var header = document.getElementById('site-header');
  var lastY = 0, ticking = false;
  function onScroll() {
    var y = window.scrollY;
    header.classList.toggle('is-scrolled', y > 8);
    header.classList.toggle('is-hidden', y > 400 && y > lastY + 4);
    if (y < lastY - 4 || y < 400) header.classList.remove('is-hidden');
    var chatEl = document.getElementById('chat');
    if (chatEl) chatEl.classList.toggle('is-compact', y > 300);
    lastY = y;
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });

  /* ---------- Reveals ---------- */
  var revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealEls.forEach(function (el, i) {
      el.style.transitionDelay = (el.closest('.hero') ? i * 60 : 0) + 'ms';
      io.observe(el);
    });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- Counters ---------- */
  var counters = document.querySelectorAll('[data-count]');
  function runCounter(el) {
    var end = +el.dataset.count, plain = el.dataset.plain, suffix = el.dataset.suffix || '';
    var start = plain ? end - 15 : 0, t0 = null, dur = 1400;
    function fmt(n) { return plain ? String(n) : n.toLocaleString('en-US'); }
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(Math.round(start + (end - start) * e)) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if ('IntersectionObserver' in window && !reduceMotion) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { runCounter(e.target); cio.unobserve(e.target); }
      });
    }, { threshold: 0.6 });
    counters.forEach(function (c) { cio.observe(c); });
  }

  /* ---------- Signature: live register entry ---------- */
  var regName = document.getElementById('reg-name');
  var regApplicant = document.getElementById('reg-applicant');
  var regStatus = document.getElementById('reg-status');
  var seal = document.getElementById('seal');
  var fBrand = document.getElementById('f-brand');
  var fName = document.getElementById('f-name');
  var stampTimer;

  function stamp() {
    seal.classList.remove('is-stamped');
    void seal.offsetWidth;
    seal.classList.add('is-stamped');
  }
  function updateRegister() {
    var b = clean(fBrand.value), n = clean(fName.value);
    regName.textContent = b || regName.dataset.empty;
    regName.classList.toggle('is-empty', !b);
    regApplicant.textContent = n || 'Your name';
    regStatus.textContent = b ? 'Ready for clearance search' : 'Awaiting clearance search';
    regStatus.classList.toggle('is-ready', !!b);
  }
  regName.classList.add('is-empty');
  if (fBrand && fName) {
    fBrand.addEventListener('input', function () {
      updateRegister();
      clearTimeout(stampTimer);
      if (clean(fBrand.value).length > 1) stampTimer = setTimeout(stamp, 650);
    });
    fName.addEventListener('input', updateRegister);
  }

  /* ---------- CTAs scroll to the nearest form ---------- */
  document.querySelectorAll('.js-to-form').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      var target = document.getElementById('check');
      if (!target) return;
      ev.preventDefault();
      target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'center' });
      var plan = a.dataset.plan;
      setTimeout(function () {
        fBrand.focus({ preventScroll: true });
        if (plan) target.dataset.plan = plan;
      }, reduceMotion ? 0 : 500);
    });
  });

  /* ---------- Lead forms ---------- */
  document.querySelectorAll('.lead-form').forEach(function (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var err = form.querySelector('.form-error');
      var brand = form.elements.brand, name = form.elements.name, phone = form.elements.phone;
      [brand, name, phone].forEach(function (i) { i.removeAttribute('aria-invalid'); });

      var bad = null, msg = '';
      if (!clean(brand.value)) { bad = brand; msg = 'Please enter your brand name.'; }
      else if (!clean(name.value)) { bad = name; msg = 'Please enter your name.'; }
      else if (!validPhone(phone.value)) { bad = phone; msg = 'Please enter a valid Pakistani mobile number, e.g. 0300 1234567.'; }
      if (bad) {
        bad.setAttribute('aria-invalid', 'true');
        err.textContent = msg;
        bad.focus();
        return;
      }
      err.textContent = '';

      var card = form.closest('.form-card');
      var plan = card.dataset.plan;
      var lines = [
        'Hello Orakser, I would like a free trademark clearance check.',
        'Brand: ' + clean(brand.value),
        'Name: ' + clean(name.value),
        'WhatsApp: ' + clean(phone.value)
      ];
      if (plan) lines.push('Interested in: ' + plan);
      lines.push('Source: ' + form.dataset.source);
      var link = waLink(lines.join('\n'));

      var done = card.querySelector('.form-done');
      done.querySelector('.done-name').textContent = clean(name.value).split(' ')[0];
      var db = done.querySelector('.done-brand');
      if (db) db.textContent = clean(brand.value);
      done.querySelector('.done-wa').href = link;
      form.hidden = true;
      done.hidden = false;
      if (card.querySelector('h2')) card.querySelector('h2').hidden = true;
      var note = card.querySelector('.form-note'); if (note) note.hidden = true;
      var flag = card.querySelector(':scope > .form-flag'); if (flag) flag.hidden = true;
      if (form.id === 'hero-form') stamp();
      window.open(link, '_blank', 'noopener');
    });
  });

  /* ---------- Tabs ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  function selectTab(tab) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      var p = document.getElementById(t.getAttribute('aria-controls'));
      p.hidden = !on;
      p.classList.toggle('is-in', on);
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { selectTab(t); });
    t.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      var n = tabs[(i + d + tabs.length) % tabs.length];
      selectTab(n); n.focus();
    });
  });

  /* ---------- FAQ: one open at a time ---------- */
  var faqs = document.querySelectorAll('.faq-list details');
  faqs.forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (d.open) faqs.forEach(function (o) { if (o !== d) o.open = false; });
    });
  });

  /* ---------- Chatbot ---------- */
  var panel = document.getElementById('chat-panel');
  var launcher = document.getElementById('chat-launcher');
  var closeBtn = document.getElementById('chat-close');
  var log = document.getElementById('chat-log');
  var chips = document.getElementById('chat-chips');
  var chatForm = document.getElementById('chat-form');
  var input = document.getElementById('chat-text');
  var teaser = document.getElementById('chat-teaser');
  var data = {}, step = 0, started = false;

  var CATEGORIES = ['Food and restaurants', 'Clothing and fashion', 'Tech and software', 'Services', 'Other'];

  var flow = [
    { key: 'brand', ask: 'Assalam-o-Alaikum! I am the Orakser IP desk. Which brand name or logo would you like to protect?',
      placeholder: 'Your brand name', check: function (v) { return v.length > 1 || 'Please type the brand name.'; } },
    { key: 'category', ask: function () { return 'Good choice. What does "' + data.brand + '" sell or offer?'; },
      chips: CATEGORIES, placeholder: 'Pick one or type it',
      check: function (v) { return v.length > 1 || 'Please tell me the category.'; } },
    { key: 'name', ask: 'Thank you. And your name, please?', placeholder: 'Full name', type: 'text',
      check: function (v) { return v.length > 1 || 'Please type your name.'; } },
    { key: 'phone', ask: function () { return 'Nice to meet you, ' + data.name.split(' ')[0] + '. What is your WhatsApp number? Your advocate will send the clearance result there.'; },
      placeholder: '0300 1234567', type: 'tel',
      check: function (v) { return validPhone(v) || 'That number does not look right. Please use a Pakistani mobile number, e.g. 0300 1234567.'; } }
  ];

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function scrollLog() { log.scrollTop = log.scrollHeight; }
  function say(text, cb) {
    var t = el('div', 'typing'); t.setAttribute('aria-hidden', 'true');
    t.appendChild(el('span')); t.appendChild(el('span')); t.appendChild(el('span'));
    log.appendChild(t); scrollLog();
    setTimeout(function () {
      t.remove();
      log.appendChild(el('div', 'msg msg-bot', text));
      scrollLog();
      if (cb) cb();
    }, reduceMotion ? 0 : 650);
  }
  function me(text) { log.appendChild(el('div', 'msg msg-me', text)); scrollLog(); }
  function setChips(list, handler) {
    chips.innerHTML = '';
    (list || []).forEach(function (c) {
      var b = el('button', 'chip', c); b.type = 'button';
      b.addEventListener('click', function () { (handler || answer)(c); });
      chips.appendChild(b);
    });
  }
  function setInput(enabled, s) {
    input.disabled = !enabled;
    chatForm.querySelector('button').disabled = !enabled;
    input.type = (s && s.type) || 'text';
    input.inputMode = (s && s.type === 'tel') ? 'tel' : 'text';
    input.placeholder = (s && s.placeholder) || 'Type your answer';
    if (enabled && !('ontouchstart' in window)) input.focus();
  }
  function ask() {
    var s = flow[step];
    setInput(false);
    say(typeof s.ask === 'function' ? s.ask() : s.ask, function () {
      setChips(s.chips);
      setInput(true, s);
    });
  }
  function answer(raw) {
    var v = clean(raw);
    if (!v) return;
    var s = flow[step];
    me(v);
    input.value = '';
    setChips(null);
    var ok = s.check(v);
    if (ok !== true) { setInput(false); say(ok, function () { setChips(s.chips); setInput(true, s); }); return; }
    data[s.key] = v;
    step++;
    if (step < flow.length) ask(); else finish();
  }
  function finish() {
    setInput(false);
    say('Thank you. Here is your request. Tap below to send it to your advocate on WhatsApp.', function () {
      var text = [
        'Hello Orakser, I would like a free trademark clearance check.',
        'Brand: ' + data.brand,
        'Category: ' + data.category,
        'Name: ' + data.name,
        'WhatsApp: ' + data.phone,
        'Source: Website chat'
      ].join('\n');
      var card = el('div', 'msg msg-summary');
      card.appendChild(el('strong', null, 'Clearance check request'));
      var dl = el('dl');
      [['Brand', data.brand], ['Category', data.category], ['Name', data.name], ['WhatsApp', data.phone]].forEach(function (r) {
        dl.appendChild(el('dt', null, r[0])); dl.appendChild(el('dd', null, r[1]));
      });
      card.appendChild(dl);
      var acts = el('div', 'msg-actions');
      var wa = el('a', 'btn btn-wa btn-block');
      wa.href = waLink(text); wa.target = '_blank'; wa.rel = 'noopener';
      wa.innerHTML = '<svg class="ico" aria-hidden="true"><use href="#i-wa"/></svg><span>Send on WhatsApp</span>';
      var call = el('a', 'btn btn-line btn-block');
      call.href = 'tel:+923000091881';
      call.innerHTML = '<svg class="ico" aria-hidden="true"><use href="#i-phone"/></svg><span>Or call 0300-0091881</span>';
      acts.appendChild(wa); acts.appendChild(call);
      card.appendChild(acts);
      log.appendChild(card);
      scrollLog();
      setChips(['Start again'], function () { data = {}; step = 0; log.innerHTML = ''; setChips(null); ask(); });
    });
  }

  function openChat() {
    panel.hidden = false;
    launcher.setAttribute('aria-expanded', 'true');
    teaser.hidden = true;
    try { sessionStorage.setItem('ork-teaser', '1'); } catch (e) {}
    if (!started) { started = true; ask(); } else { setInput(!input.disabled, flow[Math.min(step, flow.length - 1)]); }
  }
  function closeChat() {
    panel.hidden = true;
    launcher.setAttribute('aria-expanded', 'false');
    launcher.focus();
  }
  launcher.addEventListener('click', openChat);
  closeBtn.addEventListener('click', closeChat);
  document.querySelectorAll('.js-open-chat').forEach(function (b) { b.addEventListener('click', openChat); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) closeChat(); });
  chatForm.addEventListener('submit', function (e) { e.preventDefault(); if (!input.disabled) answer(input.value); });

  document.getElementById('chat-teaser-x').addEventListener('click', function () {
    teaser.hidden = true;
    try { sessionStorage.setItem('ork-teaser', '1'); } catch (e) {}
  });
  var seen = false;
  try { seen = sessionStorage.getItem('ork-teaser'); } catch (e) {}
  if (!seen) setTimeout(function () { if (panel.hidden) teaser.hidden = false; }, 7000);
})();
