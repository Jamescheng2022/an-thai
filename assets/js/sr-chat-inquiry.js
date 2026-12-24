/* SR Chat visitor inquiry button.
   Loads the SR Chat widget only after the page has finished loading, so the site never waits for it.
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
  var launcher = null;
  var closedLook = null;

  function isOpen() {
    return !!(frame && frame.isConnected && frame.style.visibility === 'visible');
  }

  function sync() {
    var open = isOpen();
    root.classList.toggle('sr-chat-open', open);
    if (fab) fab.setAttribute('aria-expanded', open ? 'true' : 'false');
    // The widget (as of Dec 2026) leaves its button showing a cross after closing; put the original look back.
    if (!open && launcher && launcher.getAttribute('aria-label') !== closedLook.label) {
      launcher.replaceChildren.apply(launcher, closedLook.nodes.map(function (n) { return n.cloneNode(true); }));
      launcher.setAttribute('aria-label', closedLook.label);
      launcher.style.padding = closedLook.padding;
    }
  }

  function watchFrame() {
    new MutationObserver(function (records) {
      records.forEach(function (record) {
        record.addedNodes.forEach(function (node) {
          if (node.tagName !== 'IFRAME' || node.src.indexOf(baseUrl + '/') !== 0) return;
          frame = node;
          frame.classList.add('sr-chat-frame');
          new MutationObserver(sync).observe(frame, { attributes: true, attributeFilter: ['style'] });
        });
      });
      sync();
    }).observe(document.body, { childList: true });
  }

  function onReady(before) {
    if (!window.SRWidget) return;
    Array.prototype.forEach.call(document.body.children, function (el) {
      if (el.tagName === 'BUTTON' && before.indexOf(el) === -1) launcher = el;
    });
    if (launcher) {
      launcher.classList.add('sr-chat-launcher');
      closedLook = {
        nodes: Array.prototype.map.call(launcher.childNodes, function (n) { return n.cloneNode(true); }),
        label: launcher.getAttribute('aria-label') || '',
        padding: launcher.style.padding
      };
    }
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

  function load() {
    var before = Array.prototype.slice.call(document.body.children);
    var tag = document.createElement('script');
    tag.src = src;
    tag.async = true;
    tag.setAttribute('data-sr-base-url', baseUrl);
    tag.setAttribute('data-sr-workspace', workspace);
    tag.onload = function () { onReady(before); };
    watchFrame();
    document.head.appendChild(tag);
  }

  function whenIdle() {
    if (window.requestIdleCallback) window.requestIdleCallback(load, { timeout: 3000 });
    else window.setTimeout(load, 300);
  }

  if (document.readyState === 'complete') whenIdle();
  else window.addEventListener('load', whenIdle, { once: true });
})();
