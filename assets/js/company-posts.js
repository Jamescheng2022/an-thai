/* Company posts written in SR Chat, shown in this site's own cards.
   Every [data-company-posts] block starts hidden and appears only when there is something to show, so a visitor never
   sees an empty frame or an error. Posts are put in as text, never as HTML. */
(function () {
  'use strict';
  var blocks = [].slice.call(document.querySelectorAll('[data-company-posts]'));
  var path = location.pathname, lang = /^\/zh\//.test(path) ? 'zh' : /^\/th\//.test(path) ? 'th' : 'en', prefix = lang === 'en' ? '' : '/' + lang;
  var W = { en: { sample: 'Sample', edited: 'Edited', photos: 'photos', video: 'Video' }, zh: { sample: '示例', edited: '已编辑', photos: '张图', video: '视频' }, th: { sample: 'ตัวอย่าง', edited: 'แก้ไขแล้ว', photos: 'ภาพ', video: 'วิดีโอ' } }[lang];

  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function day(iso) { return new Date(Date.parse(iso) + 7 * 3600e3).toISOString().slice(0, 10); }
  function langOf(s) { return /[\u0e00-\u0e7f]/.test(s) ? 'th' : /[\u3400-\u9fff]/.test(s) ? 'zh-CN' : 'en'; }

  function card(p) {
    var a = el('a', 'cp-card'); a.href = prefix + '/updates/p/' + p.id; a.setAttribute('data-post', p.id);
    var src = p.images[0] ? p.images[0].small : p.videos[0] && p.videos[0].poster;
    if (src) {
      var box = el('span', 'cp-card__img'), img = el('img');
      img.src = src; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async';
      img.onerror = function () { box.remove(); };
      box.appendChild(img);
      if (p.videos.length) box.appendChild(el('span', 'cp-badge', '▶ ' + W.video));
      else if (p.images.length > 1) box.appendChild(el('span', 'cp-badge', p.images.length + ' ' + W.photos));
      a.appendChild(box);
    }
    var body = el('span', 'cp-card__body'), meta = el('span', 'cp-meta'), time = el('time', '', day(p.publishedAt));
    time.dateTime = p.publishedAt; meta.appendChild(time);
    if (p.editedAt) meta.appendChild(el('span', '', W.edited));
    if (p.sample) meta.appendChild(el('span', 'cp-tag cp-tag--sample', W.sample));
    body.appendChild(meta);
    var own = langOf(p.title + p.text), title = el('strong', 'cp-card__title', p.title); title.lang = own; body.appendChild(title);
    if (p.text) { var ex = el('span', 'cp-card__text', p.text.replace(/\s+/g, ' ').slice(0, 180)); ex.lang = own; body.appendChild(ex); }
    a.appendChild(body);
    return a;
  }

  function load(limit, before) {
    var abort = window.AbortController ? new AbortController() : null, t = setTimeout(function () { if (abort) abort.abort(); }, 8000);
    return fetch('/api/updates?limit=' + limit + (before ? '&before=' + encodeURIComponent(before) : ''), abort ? { signal: abort.signal } : {})
      .then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { clearTimeout(t); return d && d.ok && Array.isArray(d.posts) ? d : { posts: [], next: null }; }, function () { clearTimeout(t); return { posts: [], next: null }; });
  }

  blocks.forEach(function (b) {
    var full = b.getAttribute('data-company-posts') === 'all', skip = b.getAttribute('data-exclude'), grid = b.querySelector('.cp-grid'), more = b.querySelector('[data-more]');
    var limit = full ? 12 : skip ? 4 : 3;
    function add(d) {
      var list = d.posts.filter(function (p) { return p.id !== skip; }); if (!full) list = list.slice(0, 3);
      list.forEach(function (p) { grid.appendChild(card(p)); });
      if (grid.children.length) b.hidden = false;
      if (more) { more.hidden = !d.next; more.onclick = function () { more.disabled = true; load(limit, d.next).then(function (x) { more.disabled = false; add(x); }); }; }
    }
    load(limit).then(add);
  });

  // "Ask about this" opens the chat when it is there; otherwise the link goes to the contact form.
  var ask = document.querySelector('[data-company-post-ask]');
  if (ask) ask.addEventListener('click', function (e) { if (window.SRWidget && window.SRWidget.open) { e.preventDefault(); window.SRWidget.open(); } });
})();
