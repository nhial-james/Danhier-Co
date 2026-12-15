/* Danhier & Co. – small site helpers (no dependencies). */
(function () {
  // Forms (contact, job application, newsletter) are sent to the PHP handlers in /api.
  // The contact form falls back to the visitor's email app if the handler cannot be reached.
  var mailtoFallback = function (form, data) {
    var lines = [];
    data.forEach(function (v, k) { if (typeof v === 'string' && v && ['Checkbox', 'website'].indexOf(k) < 0) lines.push(k.replace(/-/g, ' ') + ': ' + v); });
    var subject = 'Website enquiry' + (data.get('Service') ? ' – ' + data.get('Service') : '');
    window.location.href = 'mailto:' + form.getAttribute('data-mailto') + '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(lines.join('\n'));
  };
  Array.prototype.forEach.call(document.querySelectorAll('form[data-endpoint]'), function (form) {
    form.setAttribute('novalidate', '');
    form.addEventListener('submit', function (e) {
      e.preventDefault(); e.stopImmediatePropagation();
      var newsletter = form.hasAttribute('data-newsletter');
      var status = newsletter ? form.parentNode.querySelector('.newsletter-status') : null;
      var wrap = form.parentNode, done = wrap.querySelector('.w-form-done'), fail = wrap.querySelector('.w-form-fail');
      var failText = fail ? fail.querySelector('div') : null, failDefault = failText ? (failText.getAttribute('data-default') || failText.textContent) : '';
      if (failText) failText.setAttribute('data-default', failDefault);
      var showError = function (msg) {
        if (newsletter && status) { status.textContent = msg; status.classList.add('is-error'); return; }
        if (fail) { if (failText) failText.textContent = msg || failDefault; fail.style.display = 'block'; fail.setAttribute('role', 'alert'); }
      };
      if (fail) fail.style.display = 'none';
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var file = form.querySelector('input[type=file]'), max = parseInt(form.getAttribute('data-max-file') || '0', 10);
      if (file && file.files[0]) {
        if (max && file.files[0].size > max) { showError('Your CV is too large. The maximum size is 5 MB.'); return; }
        if (!/\.(pdf|docx?)$/i.test(file.files[0].name)) { showError('Please upload your CV as a PDF, DOC or DOCX file.'); return; }
      }
      var btn = form.querySelector('[type=submit]'), label = btn ? (btn.value || btn.textContent) : '';
      var busy = function (on) { if (!btn) return; btn.disabled = on; if (btn.tagName === 'INPUT') btn.value = on ? (btn.getAttribute('data-wait') || 'Sending…') : label; else btn.textContent = on ? 'Sending…' : label; };
      var data = new FormData(form);
      busy(true);
      fetch(form.getAttribute('data-endpoint'), { method: 'POST', body: data, headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return { ok: false, unavailable: true }; }).then(function (j) { j.status = r.status; return j; }); })
        .then(function (j) {
          busy(false);
          if (j.ok) {
            if (newsletter) { form.reset(); if (status) { status.classList.remove('is-error'); status.textContent = j.already ? 'You are already subscribed. Thank you!' : 'Thank you! You are now subscribed to job alerts.'; } return; }
            form.style.display = 'none'; if (done) { done.style.display = 'block'; done.setAttribute('role', 'status'); done.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
            return;
          }
          if ((j.unavailable || j.status === 404 || j.status === 405) && form.hasAttribute('data-mailto')) { mailtoFallback(form, data); return; }
          showError(j.error);
        })
        .catch(function () {
          busy(false);
          if (form.hasAttribute('data-mailto')) { mailtoFallback(form, data); return; }
          showError('');
        });
    }, true);
  });

  // CV upload: show the chosen file name; support drag and drop onto the upload box.
  Array.prototype.forEach.call(document.querySelectorAll('.cv-upload-input'), function (input) {
    var box = document.querySelector('label.cv-upload[for="' + input.id + '"]'), name = box && box.querySelector('[data-cv-name]');
    var update = function () { if (name) name.textContent = input.files[0] ? input.files[0].name : 'Choose a file or drag it here'; if (box) box.classList.toggle('has-file', !!input.files[0]); };
    input.addEventListener('change', update);
    if (box) {
      ['dragenter', 'dragover'].forEach(function (ev) { box.addEventListener(ev, function (e) { e.preventDefault(); box.classList.add('is-drag'); }); });
      ['dragleave', 'drop'].forEach(function (ev) { box.addEventListener(ev, function (e) { e.preventDefault(); box.classList.remove('is-drag'); }); });
      box.addEventListener('drop', function (e) { if (e.dataTransfer && e.dataTransfer.files.length) { input.files = e.dataTransfer.files; update(); } });
    }
  });

  // Job pages: "Apply now" reveals the application form.
  var panel = document.querySelector('[data-apply-panel]');
  var openApply = function (focus) {
    if (!panel) return;
    panel.classList.add('is-open');
    var nav = document.querySelector('.navbar'), offset = (nav ? nav.getBoundingClientRect().height : 0) + 8;
    window.scrollTo({ top: panel.getBoundingClientRect().top + window.pageYOffset - offset, behavior: 'smooth' });
    if (focus) { var first = panel.querySelector('input:not([type=hidden])'); if (first) setTimeout(function () { first.focus({ preventScroll: true }); }, 500); }
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-apply-open]'), function (a) {
    // capture phase + stopPropagation: Webflow's own same-page anchor scrolling would otherwise override the offset
    a.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); openApply(true); if (history.replaceState) history.replaceState(null, '', '#apply'); }, true);
  });
  if (panel && window.location.hash === '#apply') openApply(false);

  // Contact page: preselect the topic from ?topic=post-a-job
  var qs = new URLSearchParams(window.location.search), svc = document.getElementById('Service'), segSel = document.getElementById('Segment');
  if (svc && qs.get('topic')) svc.value = qs.get('topic');
  if (segSel && qs.get('segment')) { var o = segSel.querySelector('option[data-slug="' + qs.get('segment') + '"]'); if (o) segSel.value = o.value; }

  // WhatsApp click-to-chat with a message prefilled for the current page.
  var h1 = document.querySelector('h1'), pageName = h1 ? h1.textContent.replace(/\s+/g, ' ').trim() : document.title;
  var waText = 'Hello Danhier & Co., I found your website (' + pageName + ') and would like to know more.';
  Array.prototype.forEach.call(document.querySelectorAll('[data-wa-link]'), function (a) {
    var base = a.getAttribute('href').split('?')[0];
    a.setAttribute('href', base + '?text=' + encodeURIComponent(waText)); a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener');
  });

  // Cookie notice: analytics load only after consent.
  var loadAnalytics = function () { /* [ANALYTICS: paste the GA4 or Plausible loader here] */ };
  var notice = document.getElementById('cookie-notice'), consent = null;
  try { consent = localStorage.getItem('dc-consent'); } catch (err) {}
  if (notice && !consent) notice.hidden = false;
  if (consent === 'yes') loadAnalytics();
  Array.prototype.forEach.call(document.querySelectorAll('[data-consent]'), function (btn) {
    btn.addEventListener('click', function () {
      var v = btn.getAttribute('data-consent'); try { localStorage.setItem('dc-consent', v); } catch (err) {}
      if (notice) notice.hidden = true; if (v === 'yes') loadAnalytics();
    });
  });

  // Blog posts: copy the article link.
  Array.prototype.forEach.call(document.querySelectorAll('[data-copy-link]'), function (b) {
    b.addEventListener('click', function () {
      var msg = document.querySelector('[data-copied]'), url = b.getAttribute('data-copy-link');
      var done = function () { if (msg) { msg.textContent = 'Link copied'; setTimeout(function () { msg.textContent = ''; }, 2500); } };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt('Copy this link:', url); });
      else window.prompt('Copy this link:', url);
    });
  });

  // Jobs page: list / grid view (remembered on this device).
  var jobsList = document.getElementById('jobs-list');
  var setView = function (v) {
    if (!jobsList) return;
    jobsList.classList.toggle('is-grid', v === 'grid');
    Array.prototype.forEach.call(document.querySelectorAll('[data-view]'), function (b) {
      var on = b.getAttribute('data-view') === v; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try { localStorage.setItem('dc-view', v); } catch (err) {}
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-view]'), function (b) {
    b.addEventListener('click', function () { setView(b.getAttribute('data-view')); });
  });
  if (jobsList) { var saved = null; try { saved = localStorage.getItem('dc-view'); } catch (err) {} setView(saved === 'grid' ? 'grid' : 'list'); }

  // Vacancies: hide jobs whose closing date has passed; filters on the jobs page; closed notice on job pages.
  var today = new Date(); today.setHours(0, 0, 0, 0);
  var expired = function (iso) { if (!iso) return false; return new Date(iso + 'T23:59:59') < today; };
  Array.prototype.forEach.call(document.querySelectorAll('[data-job]'), function (el) {
    if (expired(el.getAttribute('data-deadline'))) { el.setAttribute('data-expired', ''); el.style.display = 'none'; }
  });
  var refreshEmpty = function () {
    Array.prototype.forEach.call(document.querySelectorAll('[data-jobs-list]'), function (list) {
      var visible = list.querySelectorAll('[data-job]:not([data-expired]):not([data-filtered])').length;
      var empty = document.querySelector(list.getAttribute('data-jobs-list'));
      if (empty) empty.style.display = visible ? 'none' : 'block';
      var count = document.querySelector('[data-jobs-count]');
      if (count && list.id === 'jobs-list') { var noun = count.getAttribute('data-noun') || 'item'; count.textContent = visible + ' ' + noun + (visible === 1 ? '' : 's'); }
    });
  };
  var fType = document.getElementById('job-type-filter'), fInd = document.getElementById('job-industry-filter'), fKey = document.getElementById('job-keyword-filter');
  var applyFilters = function () {
    var t = fType ? fType.value : '', i = fInd ? fInd.value : '', k = fKey ? fKey.value.trim().toLowerCase() : '';
    Array.prototype.forEach.call(document.querySelectorAll('[data-job]'), function (el) {
      var ok = (!t || el.getAttribute('data-type') === t) && (!i || (el.getAttribute('data-industry') || '').split('|').indexOf(i) > -1) &&
               (!k || el.textContent.toLowerCase().indexOf(k) > -1);
      if (ok) { el.removeAttribute('data-filtered'); if (!el.hasAttribute('data-expired')) el.style.display = ''; }
      else { el.setAttribute('data-filtered', ''); el.style.display = 'none'; }
    });
    refreshEmpty();
  };
  [fType, fInd].forEach(function (f) { if (f) f.addEventListener('change', applyFilters); });
  if (fKey) fKey.addEventListener('input', applyFilters);
  var params = new URLSearchParams(window.location.search);
  if (fKey && params.get('q')) fKey.value = params.get('q');
  if (fType && params.get('type')) fType.value = params.get('type');
  if (fInd && params.get('industry')) fInd.value = params.get('industry');
  if (document.getElementById('job-filters') && (params.get('q') || params.get('type') || params.get('industry'))) applyFilters();
  var filterForm = document.getElementById('job-filters');
  if (filterForm) filterForm.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); applyFilters(); }, true);
  refreshEmpty();
  var detail = document.querySelector('[data-job-detail]');
  if (detail && expired(detail.getAttribute('data-deadline'))) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-job-closed]'), function (n) { n.style.display = 'block'; });
    Array.prototype.forEach.call(document.querySelectorAll('[data-job-open]'), function (n) { n.style.display = 'none'; });
  }

  // Impact numbers: live count of open vacancies, and a short count-up when the numbers come into view.
  Array.prototype.forEach.call(document.querySelectorAll('[data-live-jobs]'), function (el) {
    var open = el.getAttribute('data-live-jobs').split(',').filter(function (d) { return d && !expired(d); }).length;
    if (open > 0) el.setAttribute('data-count', String(open));
  });
  var counters = document.querySelectorAll('[data-count]');
  var fmt = function (n) { return n.toLocaleString('en-GB') + '+'; };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  Array.prototype.forEach.call(counters, function (el) { el.textContent = fmt(parseInt(el.getAttribute('data-count'), 10)); });
  if (counters.length && 'IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target, target = parseInt(el.getAttribute('data-count'), 10), t0 = null;
        var step = function (ts) {
          if (!t0) t0 = ts;
          var k = Math.min((ts - t0) / 1400, 1), eased = 1 - Math.pow(1 - k, 3);
          el.textContent = fmt(Math.round(target * eased));
          if (k < 1) window.requestAnimationFrame(step);
        };
        window.requestAnimationFrame(step);
      });
    }, { threshold: 0.4 });
    Array.prototype.forEach.call(counters, function (el) { io.observe(el); });
  }

  // Safety net: a Webflow entrance animation that has not run after an element has been on screen
  // for 1.2 s (e.g. sections close to the bottom of the page) is completed so content is never hidden.
  if ('IntersectionObserver' in window) {
    var hidden = Array.prototype.filter.call(document.querySelectorAll('[data-w-id]'), function (el) { return !el.closest('.navbar'); });
    var watch = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        setTimeout(function () {
          if (parseFloat(getComputedStyle(el).opacity) < 0.1) { el.style.transition = 'opacity .6s ease, transform .6s ease'; el.style.opacity = '1'; el.style.transform = 'none'; }
          watch.unobserve(el);
        }, 1200);
      });
    }, { threshold: 0.05 });
    hidden.forEach(function (el) { watch.observe(el); });
  }

  // Insights: show articles in pages of N with a "Load more" button.
  Array.prototype.forEach.call(document.querySelectorAll('[data-paginate]'), function (list) {
    var n = parseInt(list.getAttribute('data-paginate'), 10), items = list.children, btn = document.querySelector('[data-load-more]');
    var shown = n;
    var render = function () {
      for (var j = 0; j < items.length; j++) items[j].style.display = j < shown ? '' : 'none';
      if (btn) btn.parentNode.style.display = shown >= items.length ? 'none' : '';
    };
    if (btn) btn.addEventListener('click', function () { shown += n; render(); });
    render();
  });
})();
