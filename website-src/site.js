// Nxtlvl Social: menu, staggered entrances, the live WhatsApp demo, the "build your month" planner and the booking form.
(function () {
  var doc = document.documentElement;
  doc.classList.add('js');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // mobile menu
  var burger = $('.burger'), mob = $('#mob');
  if (burger && mob) burger.addEventListener('click', function () {
    var open = mob.hasAttribute('hidden');
    if (open) mob.removeAttribute('hidden'); else mob.setAttribute('hidden', '');
    burger.setAttribute('aria-expanded', String(open));
  });

  // entrances: the parts of each section rise in turn (heading, text, then the pictures)
  var groups = {};
  $$('[data-rise]').forEach(function (el) {
    var host = el.closest('[data-sec]') || document.body, key = host.dataset.secId || (host.dataset.secId = Math.random().toString(36).slice(2));
    groups[key] = (groups[key] || 0) + 1;
    el.style.setProperty('--d', Math.min(groups[key] - 1, 6) * 0.08 + 's');
  });
  var rise = $$('[data-rise]');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
    rise.forEach(function (el) { io.observe(el); });
  } else rise.forEach(function (el) { el.classList.add('in'); });

  // live clock in India time
  var clock = $('[data-ist]');
  var tick = function () {
    if (!clock) return;
    try { clock.textContent = new Date().toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata' }).toLowerCase() + ' IST'; } catch (e) { /* old browsers keep the static text */ }
  };
  tick(); setInterval(tick, 15000);

  // the WhatsApp booking plays out, then starts again
  var chat = $('.chat');
  if (chat && !reduce) {
    var steps = $$('[data-step]', chat), typing = $('.typing', chat), stamp = $$('[data-time]', chat);
    var now = function () { try { return new Date().toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata' }).toLowerCase(); } catch (e) { return ''; } };
    var run = function () {
      steps.forEach(function (s) { s.classList.remove('on'); });
      stamp.forEach(function (s) { s.textContent = now(); });
      var i = 0;
      var next = function () {
        if (i >= steps.length) { setTimeout(run, 6000); return; }
        var s = steps[i++], bot = s.classList.contains('out');
        if (bot && typing) { typing.classList.add('on'); chat.querySelector('.chat-body').appendChild(typing); }
        setTimeout(function () {
          if (typing) typing.classList.remove('on');
          s.classList.add('on'); chat.querySelector('.chat-body').appendChild(s);
          setTimeout(next, bot ? 1500 : 1100);
        }, bot ? 1100 : 500);
      };
      next();
    };
    var started = false;   // the whole conversation shows at rest; it replays once the visitor has had a look
    steps.forEach(function (s) { s.classList.add('on'); });
    var start = function () { if (!started) { started = true; setTimeout(run, 5000); } };
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { start(); o.disconnect(); } }).observe(chat); else start();
  }

  // build your month
  var demo = $('#planner');
  if (demo) {
    var BIZ = {
      cafe: { name: 'café or restaurant', auto: ['Menu, timings and offers on DM', 'Table booking on WhatsApp'], shoot: 'Food and space shoot', lp: 'Order and reservation page' },
      clinic: { name: 'clinic', auto: ['Treatment and price questions', 'Appointment booking and reminders'], shoot: 'Clinic and team shoot', lp: 'Treatment landing page' },
      d2c: { name: 'D2C brand', auto: ['Order and delivery questions', 'Follow-ups for abandoned enquiries'], shoot: 'Product shoot', lp: 'Product launch page' },
      realestate: { name: 'real estate business', auto: ['Lead qualification: budget, area, timeline', 'Site-visit booking'], shoot: 'Property walkthrough shoot', lp: 'Project landing page' },
      education: { name: 'education business', auto: ['Admission and fee questions', 'Demo class booking'], shoot: 'Campus and faculty shoot', lp: 'Admissions landing page' },
      creator: { name: 'creator or personal brand', auto: ['Comment-to-DM links', 'Brand collab enquiry routing'], shoot: 'Content day shoot', lp: 'Link-in-bio page' },
    };
    var GOAL = { leads: { word: 'more leads', ad: 'Meta lead ads', g: 'Google Search ads for high-intent searches' }, sales: { word: 'more sales', ad: 'Meta sales campaigns with retargeting', g: 'Google Shopping and Search ads' },
      bookings: { word: 'more bookings', ad: 'Meta ads that open WhatsApp', g: 'Google Search ads with call and booking extensions' }, awareness: { word: 'brand awareness', ad: 'Meta reach and video-view campaigns', g: 'YouTube video ads' } };
    var form = $('form', demo), out = $('[data-plan]', demo);
    var val = function (n) { var el = form.elements[n]; return el && el.value; };
    var on = function (n) { var el = form.elements[n]; return !!(el && el.checked); };
    var render = function () {
      var b = BIZ[val('biz')] || BIZ.cafe, g = GOAL[val('goal')] || GOAL.leads, reels = +val('reels') || 8, shoot = +val('shoot') || 0;
      var ig = on('ch_ig'), wa = on('ch_wa'), meta = on('ch_meta'), goog = on('ch_google'), web = on('ch_web');
      var carousels = Math.max(4, Math.round(reels * 0.75)), stories = Math.max(4, Math.round(reels / 2));
      $('output[for="reels"]', demo).textContent = reels;
      var creative = [reels + ' reels with hooks, captions and covers', carousels + ' carousels and posts', stories + ' story sets'];
      if (shoot) creative.push(shoot + ' ' + (shoot > 1 ? 'shoot days: ' : 'shoot day: ') + b.shoot.toLowerCase());
      var marketing = []; if (ig) marketing.push('Instagram calendar, posting and replies'); if (meta) marketing.push(g.ad); if (goog) marketing.push(g.g); marketing.push('Monthly report on ' + g.word);
      var autos = []; if (ig || wa) autos = autos.concat(b.auto); autos.push('Every lead logged and sent to your WhatsApp');
      var webs = web ? [b.lp, 'Speed, SEO and AEO checks'] : [];
      var grp = function (t, list) { return list.length ? '<div class="group"><b>' + t + '</b><ul>' + list.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul></div>' : ''; };
      var total = reels + carousels + stories + shoot + Math.max(0, marketing.length - 1) + autos.length + webs.length;
      // calendar: reels and posts spread across four weeks, shoot days early in the month
      var cells = [], shootDays = [2, 15].slice(0, shoot);
      for (var d = 0; d < 28; d++) cells.push('');
      shootDays.forEach(function (d) { cells[d] = 'shoot'; });
      var free = []; for (var k = 0; k < 28; k++) if (!cells[k]) free.push(k);
      var slots = Math.min(free.length, reels + carousels);
      for (var p = 0; p < slots; p++) {   // exactly `reels` reels, spread evenly among the posts
        cells[free[Math.floor(p * free.length / slots)]] = Math.floor((p + 1) * reels / slots) > Math.floor(p * reels / slots) ? 'reel' : 'post';
      }
      out.innerHTML = '<div class="plan-head"><div><h3>Your month as a ' + b.name + '</h3><p>Planned for ' + g.word + '. Your strategist approves every AI draft.</p></div><span class="plan-count">' + total + ' deliverables</span></div>' +
        '<div class="cal" aria-hidden="true">' + cells.map(function (c, i) { return '<div class="' + c + '">' + (i + 1) + '</div>'; }).join('') + '</div>' +
        '<div class="legend"><span><i style="background:var(--violet)"></i>Reel</span><span><i style="background:rgba(169,92,255,.32)"></i>Post or carousel</span>' + (shoot ? '<span><i style="background:#fff"></i>Shoot day</span>' : '') + '</div>' +
        '<div class="groups">' + grp('Creative Studio', creative) + grp('AI Marketing', marketing) + grp('AI Automation', autos) + grp('Websites', webs) + '</div>';
      var summary = 'Business: ' + b.name + '. Goal: ' + g.word + '. ' + [ig && 'Instagram', wa && 'WhatsApp', meta && 'Meta ads', goog && 'Google ads', web && 'Website'].filter(Boolean).join(', ') + '. ' + reels + ' reels a month, ' + shoot + ' shoot day(s).';
      var cta = $('[data-plan-cta]', demo);
      if (cta) cta.href = '/contact?need=' + (meta || goog ? 'marketing' : (ig || wa) ? 'automation' : 'creative') + '&plan=' + encodeURIComponent(summary);
    };
    form.addEventListener('input', render); form.addEventListener('change', render);
    render();
  }

  // booking form: prefill from the planner or the closing email field, then send
  var params = new URLSearchParams(location.search);
  var bform = $('form.book');
  if (bform) {
    var need = params.get('need'), plan = params.get('plan'), em = params.get('email');
    if (need && bform.need.querySelector('option[value="' + need + '"]')) bform.need.value = need;
    if (plan) bform.message.value = 'I built this plan on your site and would like to discuss it: ' + plan.slice(0, 600);
    if (em) bform.email.value = em.slice(0, 120);
    var started2 = Date.now(), msg = $('.form-msg', bform);
    var show = function (text, ok) { msg.textContent = text; msg.className = 'form-msg ' + (ok ? 'ok' : 'err'); msg.hidden = false; };
    bform.addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = $('button[type=submit]', bform);
      var data = { name: bform.name.value.trim(), business: bform.business.value.trim(), email: bform.email.value.trim(), need: bform.need.value, message: bform.message.value.trim(), website: bform.website.value, t: started2 };
      if (data.name.length < 2) { show('Please tell us your name.'); bform.name.focus(); return; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(data.email)) { show('Please enter a valid email so we can reply.'); bform.email.focus(); return; }
      btn.disabled = true; var label = btn.textContent; btn.textContent = 'Sending…';
      fetch('/api/book', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
        .then(function (res) {
          if (res && res.ok) { bform.reset(); show('Thanks, ' + data.name.split(' ')[0] + '. We have your request and will reply by email within one business day.', true); }
          else show((res && res.error) || 'Something went wrong. Please email connect@nxtlvlsocial.ai instead.');
        })
        .catch(function () { show('Could not send right now. Please email connect@nxtlvlsocial.ai instead.'); })
        .then(function () { btn.disabled = false; btn.textContent = label; });
    });
  }
})();

// live product surfaces: agent feed, counters, typing, automation wires, the platform prompt
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var whenSeen = function (el, fn) {
    if (!el) return;
    if (!('IntersectionObserver' in window)) { fn(); return; }
    var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); fn(); } }, { threshold: 0.25 });
    o.observe(el);
  };
  var visible = true;
  document.addEventListener('visibilitychange', function () { visible = !document.hidden; });

  // count up numbers when they come into view
  var fmt = function (n, kind) { return kind === 'm' ? (n / 1e6).toFixed(1) + 'M' : kind === 'k' ? (n / 1e3).toFixed(1) + 'K' : Math.round(n).toLocaleString('en-IN'); };
  $$('[data-count]').forEach(function (el) {
    var target = +el.dataset.count, kind = el.dataset.fmt, final = el.textContent;
    if (reduce || !target) return;
    whenSeen(el, function () {
      var t0 = performance.now(), dur = 1600;
      var step = function (now) { var t = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - t, 4); el.textContent = t < 1 ? fmt(target * e, kind) : final; if (t < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    });
  });

  if (reduce) return;

  // agent activity feed
  var feed = $('[data-feed]');
  if (feed) {
    var icons = {}; $$('.row-f .av', feed).forEach(function (a, i) { icons[i] = a.innerHTML; });
    var items = [[3, 'Edit Agent', 'Captions synced on the menu reel'], [1, 'Reply Agent', 'Booked a table for 4 at 8 pm'], [0, 'Content Agent', 'Wrote 5 captions for next week'],
      [2, 'Ads Agent', 'Paused the weakest creative'], [4, 'Automation', 'Follow-up sent to Saturday leads'], [1, 'Reply Agent', 'Answered "do you deliver?" on WhatsApp'],
      [0, 'SEO Agent', 'Added 4 answers to the menu page'], [4, 'Report Agent', 'Weekly summary ready for review']];
    var k = 0;
    setInterval(function () {
      if (!visible) return;
      var it = items[k++ % items.length], row = document.createElement('div');
      row.className = 'row-f new';
      row.innerHTML = '<span class="av">' + icons[it[0]] + '</span><div><b>' + it[1] + '</b><small>' + it[2] + '</small></div><em>now</em>';
      $$('em', feed).forEach(function (m, i) { m.textContent = (i + 1) * 2 + 'm'; });
      feed.insertBefore(row, feed.firstChild);
      while (feed.children.length > 5) feed.removeChild(feed.lastChild);
    }, 2800);
  }
  // counters tick up now and then
  $$('[data-tick]').forEach(function (el, i) {
    var n = +el.dataset.tick;
    setInterval(function () { if (visible && Math.random() < 0.6) { n += 1; el.textContent = n; } }, 2200 + i * 900);
  });

  // the content agent types its hook, then starts the next one
  var typed = $('[data-type]');
  if (typed) {
    var lines = ['60 seconds inside our kitchen', 'Why regulars order this first', 'Rate our new menu, honestly'], li = 0;
    var type = function () {
      var text = lines[li++ % lines.length], j = 0;
      var t = setInterval(function () { typed.textContent = text.slice(0, ++j); if (j >= text.length) { clearInterval(t); setTimeout(type, 2600); } }, 55);
    };
    whenSeen(typed, function () { typed.textContent = ''; type(); });
  }

  // report numbers drift upward
  $$('.nums b[data-count]').forEach(function (el) {
    var n = +el.dataset.count;
    setTimeout(function () {
      setInterval(function () { if (visible && Math.random() < 0.5) { n += Math.max(1, Math.round(n * 0.002)); el.textContent = n.toLocaleString('en-IN'); } }, 1800);
    }, 2500);
  });

  // the platform prompt types itself, then the outputs appear
  var plat = $('.platform'), prompt = $('[data-prompt]');
  if (plat && prompt) {
    var full = prompt.textContent;
    whenSeen(plat, function () {
      prompt.textContent = ''; var j = 0;
      var t = setInterval(function () { prompt.textContent = full.slice(0, ++j); if (j >= full.length) clearInterval(t); }, 45);
    });
  }
})();

// ---------- agents chat app, scroll reveal, tilt and parallax ----------
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce) document.documentElement.classList.add('js-motion');

  // agents: tabs that switch conversations; messages arrive one by one
  var app = document.querySelector('[data-agentapp]');
  if (app) {
    var tabs = [].slice.call(app.querySelectorAll('[role="tab"]')), cur = 0, timers = [], auto = null, inView = false, held = false;
    var clear = function () { timers.forEach(clearTimeout); timers = []; };
    var play = function (panel) {
      var box = panel.querySelector('.aa-msgs'), ms = [].slice.call(box.querySelectorAll('[data-m]'));
      clear();
      var chips = [].slice.call(box.querySelectorAll('.stp'));
      if (reduce) { ms.forEach(function (m) { m.classList.add('on'); }); chips.forEach(function (c) { c.classList.add('done'); }); return; }
      ms.forEach(function (m) { m.classList.remove('on'); }); chips.forEach(function (c) { c.classList.remove('done'); }); box.classList.remove('is-typing');
      var t = 300;
      ms.forEach(function (m) {
        if (m.hasAttribute('data-steps')) {
          timers.push(setTimeout(function () { m.classList.add('on'); }, t)); t += 350;
          chips.forEach(function (c) { t += 520; timers.push(setTimeout(function () { c.classList.add('done'); }, t)); });
          t += 300; return;
        }
        var isAgent = m.classList.contains('am');
        if (isAgent) { timers.push(setTimeout(function () { box.classList.add('is-typing'); }, t)); t += 900; }
        timers.push(setTimeout(function () { box.classList.remove('is-typing'); m.classList.add('on'); }, t));
        t += isAgent ? 1100 : 700;
      });
    };
    var select = function (i, focus) {
      cur = (i + tabs.length) % tabs.length;
      tabs.forEach(function (tb, k) {
        var on = k === cur, pn = document.getElementById(tb.getAttribute('aria-controls'));
        tb.setAttribute('aria-selected', on ? 'true' : 'false'); tb.tabIndex = on ? 0 : -1; pn.hidden = !on;
        if (on) play(pn);
        var bar = tb.querySelector('.aa-prog');
        if (bar) { bar.classList.remove('run'); if (on && !reduce) { void bar.offsetWidth; bar.classList.add('run'); } }
      });
      if (focus) tabs[cur].focus();
    };
    var loop = function () { clearInterval(auto); if (reduce) return; auto = setInterval(function () { if (inView && !held && !document.hidden) select(cur + 1); }, 11000); };
    tabs.forEach(function (tb, k) {
      tb.addEventListener('click', function () { select(k); loop(); });
      tb.addEventListener('keydown', function (e) {
        var d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
        if (d) { e.preventDefault(); select(cur + d, true); loop(); }
        if (e.key === 'Home') { e.preventDefault(); select(0, true); } if (e.key === 'End') { e.preventDefault(); select(tabs.length - 1, true); }
      });
    });
    app.addEventListener('mouseenter', function () { held = true; }); app.addEventListener('mouseleave', function () { held = false; });
    app.addEventListener('focusin', function () { held = true; }); app.addEventListener('focusout', function () { held = false; });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { var was = inView; inView = es[0].isIntersecting; if (inView && !was) select(cur); }, { threshold: 0.35 }).observe(app);
    else select(0);
    loop();
  }

  // statement: words fill in as you scroll
  var words = document.querySelector('[data-words]');
  var spans = [];
  if (words && !reduce) {
    var hi = { agents: 1, experts: 1, business: 1 };
    words.innerHTML = words.textContent.trim().split(/\s+/).map(function (w) {
      var k = w.toLowerCase().replace(/[^a-z]/g, ''); return '<span' + (hi[k] ? ' data-hi' : '') + '>' + w + '</span>';
    }).join(' ');
    spans = [].slice.call(words.querySelectorAll('span'));
    spans.forEach(function (s) { if (s.hasAttribute('data-hi')) s.classList.add('hi'); });
  }

  // the workspace panel tilts flat as it scrolls in; the mascot drifts slower than the page
  var settle = [].slice.call(document.querySelectorAll('#workspace .console, [data-settle]')), stage = document.querySelector('[data-stage]');
  var ticking = false;
  var frame = function () {
    ticking = false;
    var vh = window.innerHeight, y = window.scrollY;
    if (spans.length) {
      var r = words.getBoundingClientRect(), p = Math.min(1, Math.max(0, (vh * 0.85 - r.top) / (r.height + vh * 0.35)));
      var n = Math.round(p * spans.length);
      for (var i = 0; i < spans.length; i++) spans[i].classList.toggle('on', i < n);
    }
    if (!reduce && window.innerWidth > 700) settle.forEach(function (el) {
      var rc = el.getBoundingClientRect(), q = Math.min(1, Math.max(0, (vh - rc.top) / (vh * 0.75)));
      el.style.transform = 'perspective(1800px) rotateX(' + ((1 - q) * 8).toFixed(2) + 'deg) scale(' + (0.97 + 0.03 * q).toFixed(3) + ')';
    });
    if (stage && !reduce && y < vh * 1.2) stage.style.setProperty('--sy', (y * -0.06).toFixed(1) + 'px');
  };
  var onScroll = function () { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  window.addEventListener('scroll', onScroll, { passive: true }); window.addEventListener('resize', onScroll); frame();
})();

// muted clips play only while on screen (and never under reduced motion)
(function () {
  var vids = document.querySelectorAll('video[data-autoplay]'); if (!vids.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) { vids.forEach(function (v) { v.setAttribute('controls', ''); v.preload = 'metadata'; }); return; }
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { var v = e.target; if (e.isIntersecting) { v.preload = 'auto'; var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause(); }); }, { threshold: 0.25 });
  vids.forEach(function (v) { io.observe(v); });
})();

// ---------- dark theme motion: card tilt, headings word by word ----------
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  // section headings rise word by word (text stays in the DOM for search)
  var heads = document.querySelectorAll('.sec-head h2, .faq h2, .close h2');
  heads.forEach(function (h) {
    if (h.querySelector('.w')) return;
    var k = 0;
    var walk = function (node) {
      [].slice.call(node.childNodes).forEach(function (ch) {
        if (ch.nodeType === 3) {
          var frag = document.createDocumentFragment();
          ch.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var sp = document.createElement('span'); sp.className = 'w'; sp.style.setProperty('--i', k++); sp.textContent = part; frag.appendChild(sp);
          });
          node.replaceChild(frag, ch);
        } else if (ch.nodeType === 1) walk(ch);
      });
    };
    walk(h); h.classList.add('split');
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: 0.4 });
    heads.forEach(function (h) { io.observe(h); });
  } else heads.forEach(function (h) { h.classList.add('in'); });
})();

// ---------- product UI motion: stat bumps, nav glide, read ticks, typed suggestions, sequenced automation flow ----------
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  var $$ = function (sel, r) { return [].slice.call((r || document).querySelectorAll(sel)); };
  // stat numbers glow when they tick
  $$('[data-tick]').forEach(function (b) { new MutationObserver(function () { b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump'); }).observe(b, { childList: true, characterData: true, subtree: true }); });
  // sidebar: the active item moves through the workspace like someone is using it
  var nav = $$('.c-nav > span');
  if (nav.length) { var ni = 0; setInterval(function () { if (document.hidden) return; nav[ni].classList.remove('on'); ni = (ni + 1) % nav.length; nav[ni].classList.add('on'); }, 3200); }
  // whatsapp: outgoing messages turn "read" a moment after the chat plays
  setTimeout(function () { $$('.msg.out').forEach(function (m, i) { setTimeout(function () { m.classList.add('on'); }, i * 900); }); }, 2500);
  // message box types suggestions
  var ph = document.querySelector('[data-ph]');
  if (ph) {
    var tips = ['Plan next week\'s reels for the café', 'Reply to new WhatsApp leads', 'Move budget to the best ad', 'Write 3 FAQ answers for Google', 'Send me this month\'s report'], ti = 0;
    var typeTip = function () {
      var text = tips[ti++ % tips.length], j = 0;
      var t = setInterval(function () {
        ph.textContent = text.slice(0, ++j);
        if (j >= text.length) {
          clearInterval(t);
          setTimeout(function () { var k = text.length; var d = setInterval(function () { ph.textContent = text.slice(0, --k); if (k <= 0) { clearInterval(d); setTimeout(typeTip, 300); } }, 22); }, 1800);
        }
      }, 45);
    };
    setTimeout(typeTip, 1200);
  }
})();

// ---------- thin section lines that draw in as each section arrives ----------
(function () {
  var secs = document.querySelectorAll('section.sec:not(.ink)');
  if (!secs.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var beams = [];
  secs.forEach(function (s) { var b = document.createElement('div'); b.className = 'beam'; b.setAttribute('aria-hidden', 'true'); s.insertBefore(b, s.firstChild); beams.push(b); });
  if (reduce || !('IntersectionObserver' in window)) { beams.forEach(function (b) { b.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -15% 0px' });
  beams.forEach(function (b) { io.observe(b); });
})();


// ---------- 3D stage: the mascot and the product cards lean with the pointer ----------
(function () {
  var stage = document.querySelector('[data-stage]');
  if (!stage) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia && window.matchMedia('(pointer: fine)').matches;
  if (reduce || !fine) return;
  var tx = 0, ty = 0, cx = 0, cy = 0, raf = null;
  var step = function () {
    cx += (tx - cx) * 0.08; cy += (ty - cy) * 0.08;
    stage.style.setProperty('--ry', cx.toFixed(2) + 'px'); stage.style.setProperty('--rx', cy.toFixed(2) + 'px');
    stage.style.setProperty('--ay', (cx * 0.7).toFixed(2) + 'deg'); stage.style.setProperty('--ax', (-cy * 0.7).toFixed(2) + 'deg');
    if (Math.abs(tx - cx) > 0.05 || Math.abs(ty - cy) > 0.05) raf = requestAnimationFrame(step); else raf = null;
  };
  var kick = function () { if (!raf) raf = requestAnimationFrame(step); };
  window.addEventListener('pointermove', function (e) {
    var r = stage.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
    tx = ((e.clientX - (r.left + r.width / 2)) / r.width) * 10; ty = ((e.clientY - (r.top + r.height / 2)) / r.height) * 10; kick();
  }, { passive: true });
  document.addEventListener('pointerleave', function () { tx = 0; ty = 0; kick(); });
})();


// ---------- photo cards tilt a little toward the pointer ----------
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia && window.matchMedia('(pointer: fine)').matches;
  if (reduce || !fine) return;
  document.querySelectorAll('.ind, .guide, .sys-item').forEach(function (c) {
    c.classList.add('tilt3d');
    c.addEventListener('pointermove', function (e) {
      var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      c.style.setProperty('--ty', (x * 6).toFixed(2) + 'deg'); c.style.setProperty('--tx', (-y * 6).toFixed(2) + 'deg');
    });
    c.addEventListener('pointerleave', function () { c.style.setProperty('--tx', '0deg'); c.style.setProperty('--ty', '0deg'); });
  });
})();


// ---------- try it: the visitor sends a message, the Reply Agent types and answers ----------
(function () {
  var body = document.querySelector('[data-ph-body]'), qs = [].slice.call(document.querySelectorAll('.try-q'));
  if (!body || !qs.length) return;
  var timer = document.querySelector('[data-ph-timer]'), clock = document.querySelector('[data-ph-clock]'), phone = document.querySelector('[data-phone]');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CHATS = [
    { q: 'Are you open tonight? Table for 4 at 9?', a: ["Hi! Yes, we're open till 11 tonight. I can hold a table for 4 at 9:00 pm. Shall I book it in your name?"], chip: 'Booking offered · lead saved', ms: 1200 },
    { q: 'Do you have vegan options?', a: ['Yes! There are 8 vegan dishes on the menu, including the jackfruit tacos and oat-milk lattes.', 'Want me to send the full menu here?'], chip: 'Menu sent as PDF', ms: 900 },
    { q: 'Birthday party for 20, any discount?', a: ['Happy early birthday! Groups of 15 or more get our party set menus.', "I've passed this to Rohan, our manager. He'll message you in a few minutes with options."], chip: 'Handed to a person · high-value lead', ms: 1400 },
    { q: 'Kya aaj live music hai?', a: ['Haan! Aaj raat 8 baje se acoustic set hai.', 'Aapke liye table book kar doon?'], chip: 'Replied in Hinglish', ms: 1100 }
  ];
  var timers = [], t0 = 42;
  var stamp = function () { t0 += 1; var m = t0 % 60, h = 11 + Math.floor(t0 / 60); return (h > 12 ? h - 12 : h) + ':' + (m < 10 ? '0' : '') + m + ' pm'; };
  var el = function (cls, html) { var d = document.createElement('div'); d.className = cls; d.innerHTML = html; return d; };
  var esc = function (s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); };
  var later = function (fn, ms) { timers.push(setTimeout(fn, ms)); };
  var trim = function () { while (body.children.length > 9) body.removeChild(body.children[1]); };
  var run = function (i) {
    timers.forEach(clearTimeout); timers = [];
    qs.forEach(function (b, k) { b.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
    var c = CHATS[i], t = stamp();
    if (clock) clock.textContent = t.replace(' pm', '');
    body.appendChild(el('ph-msg in ph-new', esc(c.q) + '<small>' + t + '</small>')); trim();
    if (timer) timer.textContent = 'Typing…';
    if (reduce) {
      c.a.forEach(function (line) { body.appendChild(el('ph-msg out', esc(line) + '<small>' + t + '</small>')); });
      body.appendChild(el('ph-chip', esc(c.chip))); trim();
      if (timer) timer.innerHTML = 'Example reply time: <b>' + (c.ms / 1000).toFixed(1) + ' s</b>'; return;
    }
    var typing = el('ph-typing', '<i></i><i></i><i></i>');
    later(function () { body.appendChild(typing); trim(); }, 350);
    var at = 350 + c.ms;
    c.a.forEach(function (line, k) {
      later(function () {
        if (typing.parentNode) typing.parentNode.removeChild(typing);
        body.appendChild(el('ph-msg out ph-new', esc(line) + '<small>' + t + '</small>'));
        if (k < c.a.length - 1) body.appendChild(typing);
        trim();
        if (k === 0 && timer) timer.innerHTML = 'Example reply time: <b>' + (c.ms / 1000).toFixed(1) + ' s</b>';
      }, at); at += 900;
    });
    later(function () { body.appendChild(el('ph-chip ph-new', esc(c.chip))); trim(); }, at - 500);
  };
  qs.forEach(function (b, k) { b.addEventListener('click', function () { if (phone) phone.classList.add('flat'); run(k); }); });
})();

// ---------- December 2026: reel sound, guide progress and contents, guide filter ----------
(function () {
  document.querySelectorAll('.snd').forEach(function (b) {
    var v = b.parentNode.querySelector('video'); if (!v) return;
    b.setAttribute('aria-label', 'Turn sound on');
    b.addEventListener('click', function () {
      var on = v.muted; v.muted = !on;
      if (on) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.setAttribute('aria-label', on ? 'Turn sound off' : 'Turn sound on');
    });
  });
  var bar = document.querySelector('.progress i'), body = document.querySelector('.article .body');
  if (bar && body) {
    var tick = function () { var r = body.getBoundingClientRect(), h = r.height - innerHeight * 0.6; bar.style.setProperty('--p', Math.max(0, Math.min(1, -r.top / (h > 0 ? h : 1)))); };
    addEventListener('scroll', tick, { passive: true }); addEventListener('resize', tick); tick();
  }
  var links = document.querySelectorAll('.toc ol a');
  if (links.length && 'IntersectionObserver' in window) {
    var map = {}; links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { links.forEach(function (a) { a.classList.remove('on'); }); var a = map[e.target.id]; if (a) a.classList.add('on'); } }); }, { rootMargin: '-20% 0px -70% 0px' });
    Object.keys(map).forEach(function (id) { var h = document.getElementById(id); if (h) io.observe(h); });
  }
  var btns = document.querySelectorAll('.chips-f button'), grid = document.querySelector('[data-filter]');
  if (btns.length && grid) btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.dataset.f; btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      grid.querySelectorAll('.guide').forEach(function (g) { g.hidden = !!f && g.dataset.tag !== f; });
    });
  });
})();

// ---------- v3: service cards stack, the equation adds up, the relay answers ----------
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var seen = function (el, fn, th) {
    if (!('IntersectionObserver' in window)) return fn();
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); fn(); } }, { threshold: th || 0.25 }); io.observe(el);
  };

  // services: each card dims and shrinks a little as the next one slides over it
  var cards = $$('[data-sc]');
  if (cards.length && !reduce) {
    var tick = false;
    var frame = function () {
      tick = false;
      if (window.innerWidth <= 820) { cards.forEach(function (c) { c.style.removeProperty('--p'); }); return; }
      for (var i = 0; i < cards.length - 1; i++) {
        var r = cards[i].getBoundingClientRect(), n = cards[i + 1].getBoundingClientRect();
        var p = Math.min(1, Math.max(0, 1 - (n.top - r.top) / r.height));
        cards[i].style.setProperty('--p', p.toFixed(3));
      }
    };
    var go = function () { if (!tick) { tick = true; requestAnimationFrame(frame); } };
    window.addEventListener('scroll', go, { passive: true }); window.addEventListener('resize', go); frame();
  }

  // the equation: terms arrive one by one, then the Nxtlvl line lands
  var eq = document.querySelector('[data-eq]');
  if (eq) {
    $$('.term, .op', eq).forEach(function (el, i) { el.style.setProperty('--k', i); });
    seen(eq, function () { eq.classList.add('go'); }, 0.3);
  }

  // the relay: pick a channel (or let it cycle); the message travels to the agent, then the results tick in
  var box = document.querySelector('[data-relay]');
  if (!box) return;
  var NS = 'http://www.w3.org/2000/svg', svg = box.querySelector('.rl-wires'), srcs = $$('.rl-s', box), core = box.querySelector('[data-rl-core]'),
      out = box.querySelector('[data-rl-out]'), say = box.querySelector('[data-rl-say]'), scen = JSON.parse(box.getAttribute('data-scen') || '[]'),
      handled = box.querySelector('[data-handled]'), hn = 1284, cur = 0, timers = [], loop = null, wires = [], outWire = null, user = false;
  var later = function (fn, ms) { timers.push(setTimeout(fn, ms)); };
  var path = function (d, cls) { var p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); if (cls) p.setAttribute('class', cls); svg.appendChild(p); return p; };
  var curve = function (a, z) { var mx = (a.x + z.x) / 2; return 'M' + a.x + ' ' + a.y + ' C' + mx + ' ' + a.y + ' ' + mx + ' ' + z.y + ' ' + z.x + ' ' + z.y; };
  var draw = function () {
    $$('path', svg).forEach(function (p) { p.remove(); }); wires = []; outWire = null;
    if (window.innerWidth <= 900) return;
    var b = box.getBoundingClientRect(), c = core.getBoundingClientRect(), o = out.getBoundingClientRect();
    srcs.forEach(function (s) { var r = s.getBoundingClientRect(); wires.push(path(curve({ x: r.right - b.left, y: r.top + r.height / 2 - b.top }, { x: c.left - b.left, y: c.top + c.height / 2 - b.top }))); });
    outWire = path(curve({ x: c.right - b.left, y: c.top + c.height / 2 - b.top }, { x: o.left - b.left - 2, y: o.top + o.height / 2 - b.top }));
    wires.forEach(function (w, i) { w.classList.toggle('on', i === cur); }); if (outWire) outWire.classList.add('on');
  };
  var pulse = function (w, delay) {
    if (!w || reduce || !w.animate) return;
    var len = w.getTotalLength(), d = path(w.getAttribute('d'), 'dot');
    d.style.strokeDasharray = '14 ' + (len + 20); d.style.strokeDashoffset = 14;
    var an = d.animate([{ strokeDashoffset: 14 }, { strokeDashoffset: -len }], { duration: 850, delay: delay || 0, easing: 'cubic-bezier(.5,0,.3,1)', fill: 'both' });
    an.onfinish = function () { d.remove(); };
  };
  var lines = ['Reading the message', 'Answering in your voice', 'Qualifying and booking', 'Done, logged for your team'];
  var play = function (i) {
    timers.forEach(clearTimeout); timers = []; cur = i;
    srcs.forEach(function (s, k) { s.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
    wires.forEach(function (w, k) { w.classList.toggle('on', k === i); });
    out.innerHTML = scen[i] || out.innerHTML;
    var items = $$('li', out);
    if (reduce) { items.forEach(function (li) { li.classList.add('on'); }); return; }
    pulse(wires[i], 0);
    later(function () { core.classList.add('rl-busy'); if (say) say.textContent = lines[0]; }, 700);
    later(function () { if (say) say.textContent = lines[1]; pulse(outWire, 0); }, 1300);
    items.forEach(function (li, k) { later(function () { li.classList.add('on'); if (say && k === 2) say.textContent = lines[2]; }, 1900 + k * 420); });
    later(function () { core.classList.remove('rl-busy'); if (say) say.textContent = lines[3]; if (handled) { hn += 1 + Math.floor(Math.random() * 3); handled.textContent = hn.toLocaleString('en-IN'); } }, 1900 + items.length * 420 + 200);
  };
  srcs.forEach(function (s, k) { s.addEventListener('click', function () { user = true; clearInterval(loop); play(k); }); });
  var to; window.addEventListener('resize', function () { clearTimeout(to); to = setTimeout(draw, 150); });
  if (reduce) { draw(); play(0); return; }
  var running = false;
  var start = function () { if (running || user) return; running = true; play(cur); loop = setInterval(function () { if (!document.hidden) play((cur + 1) % srcs.length); }, 5200); };
  var stop = function () { running = false; clearInterval(loop); };
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { if (es[0].isIntersecting) { draw(); start(); } else stop(); }, { threshold: 0.35 }).observe(box);
  else { draw(); start(); }
})();
