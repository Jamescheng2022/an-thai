/* SR Chat visitor inquiry button.
   The first press on any [data-sr-chat-entry] opens the chat window. While SR Chat is on its way the window shows that it
   is opening; the contact form is the way out when SR Chat can't be reached (assets/js/sr-chat-entry.js catches presses
   that come before this file).
   Nobody pressed yet: the SR Chat widget loads once the page has finished loading, or 2 seconds after the first view if
   some picture, video or script is still on its way. The site never waits for it.
   Desktop (>= 1024px): the widget's own button, bottom right. Phone and tablet: the existing round contact button;
   the widget's button stays hidden (it would cover the bottom tabs). */
(function () {
  'use strict';
  var self = document.currentScript, chat = window.__srChat;
  if (!self || !chat) return;
  var src = self.getAttribute('data-src');
  var baseUrl = self.getAttribute('data-base-url');
  var workspace = self.getAttribute('data-workspace');
  if (!src || !baseUrl || !workspace) return;

  var FORM_LINK_AFTER = 8000, FORM_AFTER = 30000;
  var root = document.documentElement;
  var lang = /^zh/i.test(root.lang) ? 'zh' : /^th/i.test(root.lang) ? 'th' : 'en';
  var WORDS = {
    en: { title: 'Chat with us', opening: 'Opening the chat…', slow: 'This is taking longer than usual.', form: 'Use the contact form', close: 'Close chat' },
    zh: { title: '在线咨询', opening: '正在打开对话…', slow: '网络有点慢，还在连接。', form: '改用联系表单', close: '关闭在线咨询' },
    th: { title: 'แชทกับเรา', opening: 'กำลังเปิดแชท…', slow: 'ใช้เวลานานกว่าปกติ กำลังเชื่อมต่อ', form: 'ใช้แบบฟอร์มติดต่อ', close: 'ปิดแชท' }
  }[lang];
  var formUrl = (lang === 'en' ? '' : '/' + lang) + '/contact.html#enquiry-form';
  var fab = null, opener = null, frame = null, panel = null, timers = [];
  var way = formUrl; // where a visitor who can't get the chat goes: the link of the button they pressed
  var wanted = false; // the visitor wants the chat open
  var ready = false;  // the chat page inside the frame has answered
  var widget = false; // the widget is loaded and can be opened

  function frameShown() {
    return !!(frame && frame.isConnected && frame.style.visibility === 'visible');
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }

  // The opening window: same place and size as the chat, gone as soon as the chat answers.
  function showPanel() {
    if (panel) return;
    panel = el('div', 'sr-chat-opening');
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-label', WORDS.title);
    panel.addEventListener('keydown', function (event) { if (event.key === 'Escape') leave(); });
    var bar = el('div', 'sr-chat-opening__bar'), close = el('button', 'sr-chat-opening__close', '\u00d7');
    bar.appendChild(el('strong', '', WORDS.title));
    close.type = 'button';
    close.setAttribute('aria-label', WORDS.close);
    close.addEventListener('click', leave);
    bar.appendChild(close);
    var body = el('div', 'sr-chat-opening__body'), status = el('p', '', WORDS.opening);
    status.setAttribute('role', 'status');
    var form = el('a', 'sr-chat-opening__form', WORDS.form);
    form.hidden = true;
    form.href = way;
    form.addEventListener('click', closeChat);
    body.appendChild(el('span', 'sr-chat-opening__spin'));
    body.appendChild(status);
    body.appendChild(form);
    panel.appendChild(bar);
    panel.appendChild(body);
    document.body.appendChild(panel);
    close.focus({ preventScroll: true });
    timers = [
      window.setTimeout(function () { status.textContent = WORDS.slow; form.hidden = false; }, FORM_LINK_AFTER),
      window.setTimeout(giveUp, FORM_AFTER)
    ];
  }

  function hidePanel() {
    timers.forEach(window.clearTimeout);
    timers = [];
    if (!panel) return;
    var hadFocus = panel.contains(document.activeElement);
    panel.remove();
    panel = null;
    if (hadFocus && frameShown()) frame.focus();
  }

  function sync() {
    var open = wanted || frameShown();
    if (open && !ready) showPanel(); else hidePanel();
    root.classList.toggle('sr-chat-open', open);
    if (fab) fab.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  function openChat(entry) {
    opener = entry;
    way = chat.form(entry);
    wanted = true;
    sync();
    if (widget) window.SRWidget.open();
    else start(true);
  }

  function closeChat() {
    wanted = false;
    if (widget) window.SRWidget.close();
    sync();
  }

  // Closed by hand while it was still opening: back to the button it came from.
  function leave() {
    closeChat();
    if (opener) opener.focus({ preventScroll: true });
  }

  // SR Chat can't be reached: whoever is waiting gets the contact form, and from now on the buttons are plain links.
  function giveUp() {
    var waiting = wanted && !ready;
    chat.down = true;
    closeChat();
    if (waiting) window.location.assign(way);
  }

  chat.press = function (entry) {
    if (entry === fab && (wanted || frameShown())) closeChat();
    else openChat(entry);
  };

  window.addEventListener('message', function (event) {
    var data = event.data;
    if (event.origin !== baseUrl || !frame || event.source !== frame.contentWindow || !data || data.srWidget !== true) return;
    if (data.type === 'sr-widget:close') { wanted = false; return; } // the widget closes itself, which syncs
    if (data.type !== 'sr-widget:ready' || ready) return;
    ready = true;
    // The widget shows its frame on this message. Not when the visitor has closed the window while it was opening
    // (asked now, because the frame being shown counts as opened by hand below).
    var closed = !wanted;
    window.setTimeout(function () { if (closed) closeChat(); else sync(); }, 0);
  });

  // The widget adds its button when the document is parsed, and its frame when the chat is first opened.
  function watchWidget() {
    new MutationObserver(function (records) {
      records.forEach(function (record) {
        record.addedNodes.forEach(function (node) {
          if (node.tagName === 'BUTTON' && node.style.zIndex === '2147483001') {
            node.classList.add('sr-chat-launcher');
          } else if (node.tagName === 'IFRAME' && node.src.indexOf(baseUrl + '/') === 0) {
            frame = node;
            frame.classList.add('sr-chat-frame');
            ready = false;
            var was = false;
            new MutationObserver(function () {
              var now = frameShown();
              if (now !== was) wanted = was = now; // also opened and closed by the widget's own button
              sync();
            }).observe(frame, { attributes: true, attributeFilter: ['style'] });
            was = frameShown();
            if (was) wanted = true;
            sync();
          }
        });
      });
    }).observe(document.body, { childList: true });
  }

  function insertWidget() {
    if (window.SRWidget || !document.body) return;
    var tag = document.createElement('script');
    tag.src = src;
    tag.async = true;
    tag.setAttribute('data-sr-base-url', baseUrl);
    tag.setAttribute('data-sr-workspace', workspace);
    tag.onload = function () {
      if (!window.SRWidget) { failed(); return; }
      // The widget can't be opened before it has added its button, which it does when the document is parsed.
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', widgetLoaded, { once: true });
      else widgetLoaded();
    };
    tag.onerror = function () { tag.remove(); failed(); };
    if (!watching) { watching = true; watchWidget(); }
    document.head.appendChild(tag);
  }

  function widgetLoaded() {
    widget = true;
    if (wanted) window.SRWidget.open();
  }

  // Nobody is waiting: forget this try, so that the first press tries again before it turns to the form.
  function failed() {
    if (wanted) giveUp();
    else started = inserted = false;
  }

  var started = false, inserted = false, watching = false;

  // A script added before the page's load event holds that event back until it arrives. So while the page is still
  // loading, first fetch the file (a fetch holds nothing back) and add the script only once SR Chat has answered.
  // Same credentials mode as the script, so both use one connection. A visitor who is waiting gets the script at once.
  function insertOnce() {
    if (inserted) return;
    inserted = true;
    insertWidget();
  }
  function start(now) {
    if (now === true && !inserted) { started = true; insertOnce(); return; }
    if (started) return;
    started = true;
    if (document.readyState === 'complete' || !window.fetch) insertOnce();
    else window.fetch(src, { mode: 'no-cors', credentials: 'include' }).then(insertOnce, function () { if (!inserted) failed(); });
  }

  function whenIdle() {
    if (window.requestIdleCallback) window.requestIdleCallback(start, { timeout: 1000 });
    else window.setTimeout(start, 300);
  }

  function begin() {
    fab = document.querySelector('.m-fab[data-sr-chat-entry]');
    if (fab) {
      fab.setAttribute('role', 'button');
      fab.addEventListener('keydown', function (event) {
        if (event.key !== ' ') return;
        event.preventDefault();
        fab.click();
      });
      sync();
    }
    var pressed = chat.take();
    if (pressed) openChat(pressed);

    if (document.readyState === 'complete') { whenIdle(); return; }
    // Counted from the first view, since on a slow line this script itself arrives late.
    var shown = window.performance && performance.getEntriesByName && performance.getEntriesByName('first-contentful-paint')[0];
    window.setTimeout(start, shown ? Math.max(0, 2000 - (performance.now() - shown.startTime)) : 2000);
    window.addEventListener('load', function () {
      whenIdle();
      // The film also opens by itself on this event. Not over a chat the visitor has already opened:
      // close it if its listener ran first, else let it find the dialog open and stay away.
      var film = (wanted || frameShown()) && document.querySelector('[data-film-player]');
      if (!film) return;
      if (film.open) {
        film.querySelector('[data-film-close]').click();
        if (ready && frame) frame.focus();
      } else {
        film.setAttribute('open', '');
        window.setTimeout(function () { film.removeAttribute('open'); }, 0);
      }
    }, { once: true });
  }
  begin();
})();
