/* Orakser trademark landing page */
(function () {
  'use strict';

  // WhatsApp number comes from <meta name="orakser-whatsapp"> in index.html (swap it there for testing).
  var waMeta = document.querySelector('meta[name="orakser-whatsapp"]');
  var WA_NUMBER = (waMeta && waMeta.content.replace(/\D/g, '')) || '923000091881';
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

  /* ---------- Lead reference + backend ----------
     One ID per lead (e.g. ORK-261217-7KQ2MX). It goes into the WhatsApp message, the lead
     email and the database row, so the team can match all three. */
  var ID_CHARS = '23456789ABCDEFGHJKMNPQRSTVWXYZ';
  function makeLeadId() {
    var d = new Date().toISOString().slice(2, 10).replace(/-/g, '');
    var r = '', bytes = new Uint8Array(6);
    (window.crypto || window.msCrypto).getRandomValues(bytes);
    for (var i = 0; i < bytes.length; i++) r += ID_CHARS[bytes[i] % ID_CHARS.length];
    return 'ORK-' + d + '-' + r;
  }
  function sendLead(payload) {
    payload.page = location.href.slice(0, 300);
    try {
      return fetch('/api/lead', {
        method: 'POST', keepalive: true,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      }).then(function (r) { return r.json().catch(function () { return {}; }); })
        .catch(function () { return {}; });
    } catch (e) { return Promise.resolve({}); }
  }
  // Static WhatsApp links in the page follow the configured number too.
  document.querySelectorAll('a[href^="https://wa.me/"]').forEach(function (a) {
    a.href = a.href.replace(/wa\.me\/\d+/, 'wa.me/' + WA_NUMBER);
  });

  /* ---------- Header: border on scroll, hide on scroll down ---------- */
  var header = document.getElementById('site-header');
  var lastY = 0, ticking = false;
  function onScroll() {
    var y = window.scrollY;
    header.classList.toggle('is-scrolled', y > 8);
    header.classList.toggle('is-hidden', y > 400 && y > lastY + 4);
    if (y < lastY - 4 || y < 400) header.classList.remove('is-hidden');
    var chatEl = document.getElementById('chat');
    if (chatEl) {
      chatEl.classList.toggle('is-compact', y > 300);
      // On desktop the hero form is the first contact point; the chat button waits until
      // the visitor scrolls, so it never covers the logos under the form (opens anyway if in use).
      var panelOpen = !document.getElementById('chat-panel').hidden;
      chatEl.classList.toggle('is-top', y < 160 && window.innerWidth > 900 && !panelOpen);
    }
    lastY = y;
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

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
      var leadId = makeLeadId();
      var lines = [
        'Hello Orakser, I would like a free trademark clearance check.',
        'Ref: ' + leadId,
        'Brand: ' + clean(brand.value),
        'Name: ' + clean(name.value),
        'WhatsApp: ' + clean(phone.value)
      ];
      if (plan) lines.push('Interested in: ' + plan);
      lines.push('Source: ' + form.dataset.source);
      var link = waLink(lines.join('\n'));

      // Email + database (same reference). WhatsApp opens regardless of the result.
      var hp = form.elements.website;
      sendLead({
        id: leadId, brand: clean(brand.value), name: clean(name.value), phone: clean(phone.value),
        plan: plan || null, source: form.dataset.source, website: hp ? hp.value : ''
      }).then(function (r) {
        if (r && r.id && r.id !== leadId) {
          ref.textContent = r.id;
          done.querySelector('.done-wa').href = waLink(lines.join('\n').replace(leadId, r.id));
        }
      });

      var done = card.querySelector('.form-done');
      done.querySelector('.done-name').textContent = clean(name.value).split(' ')[0];
      var db = done.querySelector('.done-brand');
      if (db) db.textContent = clean(brand.value);
      done.querySelector('.done-wa').href = link;
      var ref = done.querySelector('.done-ref strong');
      if (!ref) {
        var refP = document.createElement('p'); refP.className = 'done-ref';
        refP.appendChild(document.createTextNode('Your reference: '));
        ref = document.createElement('strong'); refP.appendChild(ref);
        done.insertBefore(refP, done.querySelector('.done-wa'));
      }
      ref.textContent = leadId;
      form.hidden = true;
      done.hidden = false;
      if (card.querySelector('h2')) card.querySelector('h2').hidden = true;
      var note = card.querySelector('.form-note'); if (note) note.hidden = true;
      var flag = card.querySelector(':scope > .form-flag'); if (flag) flag.hidden = true;
      if (form.id === 'hero-form') stamp();
      window.open(link, '_blank', 'noopener');
    });
  });

  /* ---------- Split headings: words rise in ---------- */
  var splits = document.querySelectorAll('.split');
  splits.forEach(function (h) {
    var i = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var w = document.createElement('span'); w.className = 'w';
            var inner = document.createElement('span'); inner.textContent = part; inner.style.setProperty('--i', i++);
            w.appendChild(inner); frag.appendChild(w);
          });
          n.parentNode.replaceChild(frag, n);
        } else if (n.nodeType === 1) { walk(n); }
      });
    })(h);
  });
  if ('IntersectionObserver' in window && !reduceMotion) {
    var sio = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); sio.unobserve(e.target); } });
    }, { threshold: 0.3 });
    splits.forEach(function (h) { sio.observe(h); });
  } else { splits.forEach(function (h) { h.classList.add('is-in'); }); }

  /* ---------- Scroll progress ---------- */
  var prog = document.getElementById('scroll-progress');
  if (prog) {
    var ticking = false;
    var setProg = function () {
      var max = document.documentElement.scrollHeight - innerHeight;
      prog.style.transform = 'scaleX(' + (max > 0 ? scrollY / max : 0) + ')';
      ticking = false;
    };
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(setProg); } }, { passive: true });
    setProg();
  }

  /* ---------- Risk race shows the visitor's brand name ---------- */
  var brandIn = document.getElementById('f-brand');
  var brandOut = document.querySelectorAll('.js-brand');
  if (brandIn) brandIn.addEventListener('input', function () {
    var v = brandIn.value.trim().slice(0, 40) || 'Your Brand';
    brandOut.forEach(function (b) { b.textContent = v; });
    setRaceWa();
  });
  /* Race button goes straight to WhatsApp, with the brand name if typed */
  var raceWa = document.querySelectorAll('.js-race-wa');
  function setRaceWa() {
    var name = brandIn ? brandIn.value.trim().slice(0, 40) : '';
    var href = waLink('Hello Orakser, I want to check if my brand name' + (name ? ' "' + name + '"' : '') + ' is free to register, before someone else files it.');
    raceWa.forEach(function (a) { a.href = href; });
  }
  setRaceWa();

  /* ---------- Services: cursor spotlight ---------- */
  document.querySelectorAll('.svc').forEach(function (c) {
    c.addEventListener('pointermove', function (e) {
      var r = c.getBoundingClientRect();
      c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      c.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  /* ---------- Magnetic buttons (fine pointers only) ---------- */
  if (!reduceMotion && matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.magnetic').forEach(function (m) {
      m.style.transition = 'transform .5s cubic-bezier(.34,1.56,.64,1), color .35s, border-color .35s';
      m.addEventListener('pointermove', function (e) {
        var r = m.getBoundingClientRect();
        m.style.transform = 'translate(' + (e.clientX - r.left - r.width / 2) * 0.15 + 'px,' + (e.clientY - r.top - r.height / 2) * 0.3 + 'px)';
      });
      m.addEventListener('pointerleave', function () { m.style.transform = ''; });
    });
  }

  /* ---------- Process: scroll-activated steps, counter, ring, time ---------- */
  var steps = Array.prototype.slice.call(document.querySelectorAll('.p-step'));
  var pNow = document.getElementById('p-now'), pBar = document.getElementById('p-bar');
  var pRing = document.getElementById('p-ring'), pTime = document.getElementById('p-time');
  var current = -1;
  function setStep(i) {
    if (i === current || i < 0) return;
    current = i;
    steps.forEach(function (c, k) { c.classList.toggle('is-active', k === i); });
    var f = (i + 1) / steps.length;
    if (pNow) pNow.textContent = ('0' + (i + 1)).slice(-2);
    if (pBar) pBar.style.transform = 'scaleX(' + f + ')';
    if (pRing) pRing.style.strokeDashoffset = 327 * (1 - f);
    if (pTime) {
      pTime.textContent = steps[i].dataset.time;
      pTime.classList.remove('is-swap'); void pTime.offsetWidth; pTime.classList.add('is-swap');
    }
  }
  if (steps.length && 'IntersectionObserver' in window) {
    var pio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) setStep(steps.indexOf(e.target)); });
    }, { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach(function (c) { pio.observe(c); });
  }

  /* ---------- Brands: logos travel the track (line, then loop), continuously ----------
     Start on the right as grey "unprotected" brands, move left, climb into the loop and turn
     full colour. The one nearest the top of the loop is "Now protecting"; at the end of the
     track each logo gets its ® and fades out while the next ones keep arriving. */
  (function () {
    var orbit = document.getElementById('orbit');
    var track = document.getElementById('track');
    var items = Array.prototype.slice.call(document.querySelectorAll('#orbit-logos li'));
    if (!orbit || !track || !items.length || !track.getTotalLength) return;
    var L = track.getTotalLength();
    var enter = 400 / L;                     // the straight line is 400 units long
    var n = items.length, cycle = 48;        // seconds for one logo to run the whole track
    var t = 0, running = false, paused = false, last = 0, active = -1, forced = -1;
    var TOP = { x: 280, y: 50 };
    var logoEl = document.getElementById('orbit-logo');

    function place() {
      var best = -1, bestD = 1e9;
      items.forEach(function (li, i) {
        var p = ((t / cycle) + i / n) % 1;
        var pt = track.getPointAtLength(p * L);
        li.style.left = (pt.x / 6) + '%';
        li.style.top = (pt.y / 6) + '%';
        var inLoop = p > enter + 0.03;
        var grow = Math.min(1, Math.max(0, (p - enter) / 0.08));
        li.style.setProperty('--s', (0.72 + 0.28 * grow).toFixed(3));
        var fade = p < 0.04 ? p / 0.04 : p > 0.9 ? (1 - p) / 0.1 : 1;
        li.style.opacity = fade.toFixed(3);
        li.classList.toggle('is-line', !inLoop);
        li.classList.toggle('is-done', p > 0.82);
        if (inLoop && p < 0.82) {
          var d = (pt.x - TOP.x) * (pt.x - TOP.x) + (pt.y - TOP.y) * (pt.y - TOP.y);
          if (d < bestD) { bestD = d; best = i; }
        }
      });
      if (forced > -1) best = forced;
      if (best > -1) setActive(best);
    }
    function setActive(i) {
      if (i === active) return;
      active = i;
      items.forEach(function (li, k) { li.classList.toggle('is-active', k === i); });
      if (logoEl) {
        logoEl.src = items[i].querySelector('img').getAttribute('src');
        logoEl.alt = items[i].dataset.name;
        var box = logoEl.parentNode; box.classList.remove('is-swap'); void box.offsetWidth; box.classList.add('is-swap');
      }
    }
    function tick(now) {
      if (!running) return;
      if (last && !paused) t += Math.min((now - last) / 1000, 0.05);
      last = now; place();
      requestAnimationFrame(tick);
    }
    items.forEach(function (li, i) {
      li.addEventListener('mouseenter', function () { forced = i; paused = true; place(); });
      li.addEventListener('mouseleave', function () { forced = -1; paused = false; });
      li.addEventListener('click', function () { forced = i; place(); });
    });
    t = cycle * 0.02; place();
    if (reduceMotion || !('IntersectionObserver' in window)) return;
    new IntersectionObserver(function (en) {
      var vis = en[0].isIntersecting;
      if (vis && !running) { running = true; last = 0; requestAnimationFrame(tick); }
      if (!vis) running = false;
    }).observe(orbit);
  })();

  /* ---------- Proof: YouTube shorts load only on click ---------- */
  document.querySelectorAll('.video[data-yt]').forEach(function (v) {
    var thumb = v.querySelector('img');
    if (thumb) thumb.addEventListener('error', function () { thumb.style.visibility = 'hidden'; });
    v.addEventListener('click', function () {
      if (v.classList.contains('is-playing')) return;
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + v.dataset.yt + '?autoplay=1&rel=0&playsinline=1';
      f.title = 'Orakser client testimonial';
      f.allow = 'autoplay; encrypted-media; picture-in-picture';
      f.allowFullScreen = true;
      v.appendChild(f);
      v.classList.add('is-playing');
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
      var leadId = makeLeadId();
      sendLead({ id: leadId, brand: data.brand, name: data.name, phone: data.phone, category: data.category, source: 'Website chat' });
      var text = [
        'Hello Orakser, I would like a free trademark clearance check.',
        'Ref: ' + leadId,
        'Brand: ' + data.brand,
        'Category: ' + data.category,
        'Name: ' + data.name,
        'WhatsApp: ' + data.phone,
        'Source: Website chat'
      ].join('\n');
      var card = el('div', 'msg msg-summary');
      card.appendChild(el('strong', null, 'Clearance check request'));
      var dl = el('dl');
      [['Reference', leadId], ['Brand', data.brand], ['Category', data.category], ['Name', data.name], ['WhatsApp', data.phone]].forEach(function (r) {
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
    document.getElementById('chat').classList.remove('is-top');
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
