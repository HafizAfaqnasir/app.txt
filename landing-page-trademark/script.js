(function () {
  'use strict';

  var WHATSAPP_NUMBER = '923000091881';
  var prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ========================================================================
     1. READING SCROLL PROGRESS BAR
     ======================================================================== */
  var progressBar = document.getElementById('scroll-progress');
  function updateScrollProgress() {
    if (!progressBar) return;
    var scrollTop = window.scrollY || document.documentElement.scrollTop;
    var docHeight = document.documentElement.scrollHeight - window.innerHeight;
    var pct = docHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / docHeight) * 100)) : 0;
    progressBar.style.width = pct + '%';
  }
  window.addEventListener('scroll', updateScrollProgress, { passive: true });
  updateScrollProgress();

  /* ========================================================================
     2. SPLIT-FLAP COUNTDOWN TIMER (Persistent 01h 12m 36s Priority Window)
     ======================================================================== */
  (function initFlipClock() {
    var STORAGE_KEY = 'orakser_priority_window_end';
    var DEFAULT_MS = ((1 * 3600) + (12 * 60) + 36) * 1000;
    var h1 = document.getElementById('fc-h1');
    var h2 = document.getElementById('fc-h2');
    var m1 = document.getElementById('fc-m1');
    var m2 = document.getElementById('fc-m2');
    var s1 = document.getElementById('fc-s1');
    var s2 = document.getElementById('fc-s2');
    if (!h1 || !s2) return;

    var endTime;
    try {
      var saved = parseInt(localStorage.getItem(STORAGE_KEY), 10);
      if (!saved || saved <= Date.now()) {
        endTime = Date.now() + DEFAULT_MS;
        localStorage.setItem(STORAGE_KEY, String(endTime));
      } else {
        endTime = saved;
      }
    } catch (err) {
      endTime = Date.now() + DEFAULT_MS;
    }

    function setDigit(el, nextChar) {
      if (el.textContent !== nextChar) {
        el.textContent = nextChar;
        if (!prefersReducedMotion) {
          el.classList.remove('is-flipping');
          void el.offsetWidth; // trigger CSS reflow for split-flap beat
          el.classList.add('is-flipping');
        }
      }
    }

    function tick() {
      var diff = endTime - Date.now();
      if (diff <= 0) {
        endTime = Date.now() + DEFAULT_MS;
        try { localStorage.setItem(STORAGE_KEY, String(endTime)); } catch (e) {}
        diff = DEFAULT_MS;
      }
      var totalSec = Math.floor(diff / 1000);
      var hrs = String(Math.floor(totalSec / 3600)).padStart(2, '0');
      var mins = String(Math.floor((totalSec % 3600) / 60)).padStart(2, '0');
      var secs = String(totalSec % 60).padStart(2, '0');

      setDigit(h1, hrs[0]);
      setDigit(h2, hrs[1]);
      setDigit(m1, mins[0]);
      setDigit(m2, mins[1]);
      setDigit(s1, secs[0]);
      setDigit(s2, secs[1]);
    }

    tick();
    setInterval(tick, 1000);
  })();

  /* ========================================================================
     3. GSAP 3 + SCROLLTRIGGER AWARD-GRADE CHOREOGRAPHY
     ======================================================================== */
  if (typeof window.gsap !== 'undefined' && !prefersReducedMotion) {
    var gsap = window.gsap;
    if (typeof window.ScrollTrigger !== 'undefined') {
      gsap.registerPlugin(window.ScrollTrigger);
    }

    // Hero Stagger Entrance
    var heroTl = gsap.timeline({ defaults: { ease: 'power3.out' } });
    heroTl
      .from('.js-hero-stagger', {
        y: 26,
        opacity: 0,
        duration: 0.72,
        stagger: 0.08,
        clearProps: 'transform,opacity'
      })
      .from('.js-hero-card', {
        y: 34,
        scale: 0.98,
        opacity: 0,
        duration: 0.8,
        clearProps: 'transform,opacity'
      }, '-=0.55');

    // Subtle ScrollTrigger Parallax on ™ and ® Hero Watermarks
    if (typeof window.ScrollTrigger !== 'undefined') {
      gsap.utils.toArray('.js-parallax').forEach(function (el) {
        var speed = parseFloat(el.getAttribute('data-speed')) || 30;
        gsap.to(el, {
          y: speed,
          ease: 'none',
          scrollTrigger: {
            trigger: '.hero',
            start: 'top top',
            end: 'bottom top',
            scrub: true
          }
        });
      });

      // Single-element scroll reveals
      gsap.utils.toArray('.js-reveal').forEach(function (el) {
        gsap.from(el, {
          y: 30,
          opacity: 0,
          duration: 0.75,
          ease: 'power3.out',
          clearProps: 'transform,opacity',
          scrollTrigger: {
            trigger: el,
            start: 'top 86%',
            once: true
          }
        });
      });

      // Staggered card grids
      gsap.utils.toArray('.js-stagger-group').forEach(function (group) {
        var items = group.querySelectorAll('.js-stagger-item');
        if (!items.length) return;
        gsap.from(items, {
          y: 32,
          opacity: 0,
          duration: 0.68,
          stagger: 0.1,
          ease: 'power3.out',
          clearProps: 'transform,opacity',
          scrollTrigger: {
            trigger: group,
            start: 'top 85%',
            once: true
          }
        });
      });
    }
  }

  /* ========================================================================
     4. GSAP / FALLBACK ANIMATED NUMBER COUNTERS
     ======================================================================== */
  var counterEls = document.querySelectorAll('.counter-num[data-count]');

  function runCounter(el) {
    var target = parseInt(el.getAttribute('data-count'), 10);
    var suffix = el.getAttribute('data-suffix') || '';
    if (isNaN(target) || prefersReducedMotion) {
      el.textContent = target.toLocaleString() + suffix;
      return;
    }

    if (typeof window.gsap !== 'undefined') {
      var obj = { val: 0 };
      window.gsap.to(obj, {
        val: target,
        duration: 1.4,
        ease: 'power2.out',
        onUpdate: function () {
          el.textContent = Math.round(obj.val).toLocaleString() + suffix;
        }
      });
      return;
    }

    var start = null;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / 1300, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(eased * target).toLocaleString() + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  if ('IntersectionObserver' in window && counterEls.length) {
    var counterObs = new IntersectionObserver(function (entries, observer) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          runCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.35 });

    counterEls.forEach(function (el) {
      counterObs.observe(el);
    });
  }

  /* ========================================================================
     5. HERO 2-STEP QUALIFICATION FORM + WHATSAPP HANDOFF
     ======================================================================== */
  var state = {
    assetType: 'Brand Name',
    scope: 'Single Class',
    searchedBefore: 'No, Check For Me',
    contactMethod: 'WhatsApp'
  };

  var form = document.getElementById('trademark-form');
  var step1Panel = document.getElementById('step-1-panel');
  var step2Panel = document.getElementById('step-2-panel');
  var successPanel = document.getElementById('form-success-panel');
  var stepIndicator = document.getElementById('step-indicator');
  var progressFill = document.getElementById('progress-fill');

  var brandInput = document.getElementById('brand-name');
  var nameInput = document.getElementById('client-name');
  var phoneInput = document.getElementById('client-phone');
  var emailInput = document.getElementById('client-email');

  var step1Error = document.getElementById('step-1-error');
  var step2Error = document.getElementById('step-2-error');

  var nextStepBtn = document.getElementById('next-step-btn');
  var prevStepBtn = document.getElementById('prev-step-btn');
  var directWaBtn = document.getElementById('direct-wa-btn');
  var successWaLink = document.getElementById('success-wa-link');
  var successSummary = document.getElementById('success-summary');

  function setPressedChoice(group, value) {
    state[group] = value;
    document.querySelectorAll('.choice-btn[data-group="' + group + '"]').forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-value') === value ? 'true' : 'false');
    });
  }

  document.querySelectorAll('.choice-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var group = btn.getAttribute('data-group');
      var value = btn.getAttribute('data-value');
      if (group && value) {
        setPressedChoice(group, value);
      }
    });
  });

  function animatePanelIn(panel) {
    if (typeof window.gsap !== 'undefined' && !prefersReducedMotion && panel) {
      window.gsap.fromTo(panel, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.32, ease: 'power2.out' });
    }
  }

  function goToStep(step) {
    if (step === 1) {
      step1Panel.hidden = false;
      step2Panel.hidden = true;
      successPanel.hidden = true;
      stepIndicator.textContent = 'Step 1 of 2 · Brand Check';
      progressFill.style.width = '50%';
      animatePanelIn(step1Panel);
      brandInput.focus();
    } else if (step === 2) {
      step1Panel.hidden = true;
      step2Panel.hidden = false;
      successPanel.hidden = true;
      stepIndicator.textContent = 'Step 2 of 2 · Confidential Contact';
      progressFill.style.width = '100%';
      animatePanelIn(step2Panel);
      nameInput.focus();
    }
  }

  function validateStep1() {
    if (!brandInput.value.trim()) {
      step1Error.textContent = 'Please enter the brand or logo name you want us to check.';
      brandInput.focus();
      return false;
    }
    step1Error.textContent = '';
    return true;
  }

  function validateStep2() {
    if (!nameInput.value.trim()) {
      step2Error.textContent = 'Please enter your full name.';
      nameInput.focus();
      return false;
    }
    if (!phoneInput.value.trim() || phoneInput.value.replace(/\D/g, '').length < 7) {
      step2Error.textContent = 'Please enter a valid phone or WhatsApp number.';
      phoneInput.focus();
      return false;
    }
    step2Error.textContent = '';
    return true;
  }

  function openWhatsAppMessage(lines, shouldOpenWindow) {
    var url = 'https://wa.me/' + WHATSAPP_NUMBER + '?text=' + encodeURIComponent(lines.join('\n'));
    if (shouldOpenWindow) {
      window.open(url, '_blank', 'noopener,noreferrer');
    }
    return url;
  }

  function completeHeroForm(openWa) {
    var brand = brandInput.value.trim();
    var lines = [
      'Hello Orakser IP Team, I need a Free Trademark Clearance Check:',
      '- Brand / Logo Name: ' + brand,
      '- Asset Type: ' + state.assetType,
      '- Filing Scope: ' + state.scope,
      '- Search Status: ' + state.searchedBefore,
      '- Name: ' + nameInput.value.trim(),
      '- Phone: ' + phoneInput.value.trim(),
      '- Email: ' + (emailInput.value.trim() || 'Not provided'),
      '- Preferred Contact: ' + state.contactMethod
    ];
    var waUrl = openWhatsAppMessage(lines, openWa);

    step1Panel.hidden = true;
    step2Panel.hidden = true;
    successPanel.hidden = false;
    stepIndicator.textContent = 'Completed · Free Check Queued';
    progressFill.style.width = '100%';
    successWaLink.href = waUrl;
    successSummary.textContent =
      'Thank you, ' + nameInput.value.trim() + '. Your free clearance check request for "' +
      brand + '" (' + state.scope + ') is queued. Our team replies within 2 hours during office hours.';
    animatePanelIn(successPanel);
  }

  if (nextStepBtn) {
    nextStepBtn.addEventListener('click', function () {
      if (validateStep1()) goToStep(2);
    });
  }
  if (prevStepBtn) {
    prevStepBtn.addEventListener('click', function () {
      goToStep(1);
    });
  }
  if (directWaBtn) {
    directWaBtn.addEventListener('click', function () {
      if (validateStep2()) completeHeroForm(true);
    });
  }
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!step1Panel.hidden) {
        if (validateStep1()) goToStep(2);
        return;
      }
      if (validateStep2()) {
        completeHeroForm(state.contactMethod === 'WhatsApp');
      }
    });
  }

  /* ========================================================================
     6. SERVICE TABS WITH GSAP PANEL TRANSITION
     ======================================================================== */
  var tabButtons = document.querySelectorAll('.tab-btn[role="tab"]');
  var tabPanels = document.querySelectorAll('.tab-panel[role="tabpanel"]');

  tabButtons.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var targetId = tab.getAttribute('aria-controls');
      tabButtons.forEach(function (btn) {
        btn.setAttribute('aria-selected', btn === tab ? 'true' : 'false');
      });
      tabPanels.forEach(function (panel) {
        var isTarget = panel.id === targetId;
        panel.hidden = !isTarget;
        if (isTarget) {
          animatePanelIn(panel);
        }
      });
    });
  });

  /* ========================================================================
     7. FAQ ACCORDION
     ======================================================================== */
  var faqTriggers = document.querySelectorAll('.faq-trigger');
  faqTriggers.forEach(function (trigger) {
    trigger.addEventListener('click', function () {
      var expanded = trigger.getAttribute('aria-expanded') === 'true';
      var panelId = trigger.getAttribute('aria-controls');
      var targetPanel = panelId ? document.getElementById(panelId) : null;

      faqTriggers.forEach(function (other) {
        other.setAttribute('aria-expanded', 'false');
        var otherPanel = document.getElementById(other.getAttribute('aria-controls'));
        if (otherPanel) otherPanel.hidden = true;
      });

      if (!expanded && targetPanel) {
        trigger.setAttribute('aria-expanded', 'true');
        targetPanel.hidden = false;
        animatePanelIn(targetPanel);
      }
    });
  });

  /* ========================================================================
     8. INTERACTIVE QUOTE MODAL
     ======================================================================== */
  var modal = document.getElementById('quote-modal');
  var modalCloseBtn = document.getElementById('modal-close-btn');
  var modalPackagePill = document.getElementById('modal-package-pill');
  var modalForm = document.getElementById('modal-form');
  var modalBrand = document.getElementById('modal-brand');
  var modalName = document.getElementById('modal-name');
  var modalPhone = document.getElementById('modal-phone');
  var modalError = document.getElementById('modal-error');
  var selectedPackage = 'Trademark Registration';
  var lastFocusedEl = null;

  function openModal(pkgName) {
    selectedPackage = pkgName || 'Trademark Registration';
    if (modalPackagePill) modalPackagePill.textContent = selectedPackage;
    lastFocusedEl = document.activeElement;
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    setTimeout(function () {
      if (modalBrand) modalBrand.focus();
    }, 80);
  }

  function closeModal() {
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    if (lastFocusedEl && typeof lastFocusedEl.focus === 'function') {
      lastFocusedEl.focus();
    }
  }

  document.querySelectorAll('.js-open-modal').forEach(function (btn) {
    btn.addEventListener('click', function () {
      openModal(btn.getAttribute('data-package'));
    });
  });

  if (modalCloseBtn) modalCloseBtn.addEventListener('click', closeModal);
  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeModal();
    });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && modal && modal.classList.contains('is-open')) {
      closeModal();
    }
  });

  if (modalForm) {
    modalForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!modalBrand.value.trim()) {
        modalError.textContent = 'Please enter your brand or logo name.';
        modalBrand.focus();
        return;
      }
      if (!modalName.value.trim()) {
        modalError.textContent = 'Please enter your full name.';
        modalName.focus();
        return;
      }
      if (!modalPhone.value.trim() || modalPhone.value.replace(/\D/g, '').length < 7) {
        modalError.textContent = 'Please enter a valid phone or WhatsApp number.';
        modalPhone.focus();
        return;
      }
      modalError.textContent = '';

      openWhatsAppMessage([
        'Hello Orakser IP Team, I am requesting a quote:',
        '- Selected Scope: ' + selectedPackage,
        '- Brand / Logo Name: ' + modalBrand.value.trim(),
        '- Name: ' + modalName.value.trim(),
        '- Phone: ' + modalPhone.value.trim()
      ], true);
      closeModal();
    });
  }

  /* ========================================================================
     9. BOTTOM CONSULTATION FORM
     ======================================================================== */
  var bottomForm = document.getElementById('bottom-form');
  var bottomName = document.getElementById('bottom-name');
  var bottomPhone = document.getElementById('bottom-phone');
  var bottomBrand = document.getElementById('bottom-brand');
  var bottomError = document.getElementById('bottom-error');

  if (bottomForm) {
    bottomForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!bottomName.value.trim()) {
        bottomError.textContent = 'Please enter your full name.';
        bottomName.focus();
        return;
      }
      if (!bottomPhone.value.trim() || bottomPhone.value.replace(/\D/g, '').length < 7) {
        bottomError.textContent = 'Please enter a valid phone or WhatsApp number.';
        bottomPhone.focus();
        return;
      }
      if (!bottomBrand.value.trim()) {
        bottomError.textContent = 'Please tell us your brand name or trademark question.';
        bottomBrand.focus();
        return;
      }
      bottomError.textContent = '';

      openWhatsAppMessage([
        'Hello Orakser IP Team, Free Consultation Request:',
        '- Name: ' + bottomName.value.trim(),
        '- Phone: ' + bottomPhone.value.trim(),
        '- Brand / Requirement: ' + bottomBrand.value.trim()
      ], true);
    });
  }

  /* ========================================================================
     10. LIVE IP CONCIERGE CHAT WIDGET
     ======================================================================== */
  var chatLauncher = document.getElementById('chat-launcher-btn');
  var chatDrawer = document.getElementById('chat-drawer');
  var chatCloseBtn = document.getElementById('chat-close-btn');
  var chatForm = document.getElementById('chat-form');
  var chatInput = document.getElementById('chat-input');

  function toggleChat(open) {
    if (!chatDrawer || !chatLauncher) return;
    chatDrawer.hidden = !open;
    chatLauncher.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      animatePanelIn(chatDrawer);
      if (chatInput) chatInput.focus();
    }
  }

  if (chatLauncher) {
    chatLauncher.addEventListener('click', function () {
      toggleChat(chatDrawer.hidden);
    });
  }
  if (chatCloseBtn) {
    chatCloseBtn.addEventListener('click', function () {
      toggleChat(false);
    });
  }

  document.querySelectorAll('.js-chat-chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      var msg = chip.getAttribute('data-msg');
      if (msg) openWhatsAppMessage([msg], true);
    });
  });

  if (chatForm) {
    chatForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var txt = chatInput.value.trim();
      if (!txt) return;
      openWhatsAppMessage(['Hello Orakser IP Desk: ' + txt], true);
      chatInput.value = '';
    });
  }
})();
