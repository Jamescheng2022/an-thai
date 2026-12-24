/* SR Chat visitor inquiry button.
   Loads the SR Chat widget once the page has finished loading, or 2 seconds after the first view if some
   picture, video or script is still on its way, so the button shows within about 3 seconds. The site never waits for it.
   Desktop (>= 1024px): the widget's own button, bottom right.
   Phone and tablet: the existing round contact button opens the chat; the widget's button stays hidden
   (it would cover the bottom tabs). If SR Chat is unreachable, that button keeps opening the contact form. */
(function () {
  'use strict';
  var self = document.currentScript;
  if (!self) return;
  var src = self.getAttribute('data-src');
  var baseUrl = self.getAttribute('data-base-url');
  var workspace = self.getAttribute('data-workspace');
  if (!src || !baseUrl || !workspace) return;

  var root = document.documentElement;
  var fab = document.querySelector('.m-fab[data-sr-chat-entry]');
  var frame = null;

  function isOpen() {
    return !!(frame && frame.isConnected && frame.style.visibility === 'visible');
  }

  function sync() {
    var open = isOpen();
    root.classList.toggle('sr-chat-open', open);
    if (fab) fab.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  // The widget adds its button when the document is parsed, and its frame when the chat is first opened.
  function watchWidget() {
    new MutationObserver(function (records) {
      records.forEach(function (record) {
        record.addedNodes.forEach(function (node) {
          if (node.tagName === 'BUTTON' && node.style.zIndex === '2147483001') {
            node.classList.add('sr-chat-launcher');
            onReady();
          } else if (node.tagName === 'IFRAME' && node.src.indexOf(baseUrl + '/') === 0) {
            frame = node;
            frame.classList.add('sr-chat-frame');
            new MutationObserver(sync).observe(frame, { attributes: true, attributeFilter: ['style'] });
          }
        });
      });
      sync();
    }).observe(document.body, { childList: true });
  }

  function onReady() {
    if (!fab) return;
    fab.setAttribute('role', 'button');
    sync();
    fab.addEventListener('click', function (event) {
      if (!window.SRWidget || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (isOpen()) window.SRWidget.close();
      else window.SRWidget.open();
    });
    fab.addEventListener('keydown', function (event) {
      if (event.key !== ' ') return;
      event.preventDefault();
      fab.click();
    });
  }

  function insertWidget() {
    var tag = document.createElement('script');
    tag.src = src;
    tag.async = true;
    tag.setAttribute('data-sr-base-url', baseUrl);
    tag.setAttribute('data-sr-workspace', workspace);
    watchWidget();
    document.head.appendChild(tag);
  }

  // A script added before the page's load event holds that event back until it arrives. So while the page is still
  // loading, first fetch the file (a fetch holds nothing back) and add the script only once SR Chat has answered.
  // Same credentials mode as the script, so both use one connection.
  var started = false;
  function start() {
    if (started) return;
    started = true;
    if (document.readyState === 'complete' || !window.fetch) insertWidget();
    else window.fetch(src, { mode: 'no-cors', credentials: 'include' }).then(insertWidget, function () {});
  }

  function whenIdle() {
    if (window.requestIdleCallback) window.requestIdleCallback(start, { timeout: 1000 });
    else window.setTimeout(start, 300);
  }

  if (document.readyState === 'complete') whenIdle();
  else {
    // Counted from the first view, since on a slow line this script itself arrives late.
    var shown = window.performance && performance.getEntriesByName && performance.getEntriesByName('first-contentful-paint')[0];
    window.setTimeout(start, shown ? Math.max(0, 2000 - (performance.now() - shown.startTime)) : 2000);
    window.addEventListener('load', function () {
      whenIdle();
      // The film also opens by itself on this event. Not over a chat the visitor has already opened:
      // close it if its listener ran first, else let it find the dialog open and stay away.
      var film = isOpen() && document.querySelector('[data-film-player]');
      if (!film) return;
      if (film.open) {
        film.querySelector('[data-film-close]').click();
        frame.focus();
      } else {
        film.setAttribute('open', '');
        window.setTimeout(function () { film.removeAttribute('open'); }, 0);
      }
    }, { once: true });
  }
})();
