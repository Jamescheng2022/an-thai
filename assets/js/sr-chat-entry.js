/* Put inline in the head of every page by scripts/build-static.cjs, before the first button a visitor can press.
   A press on any [data-sr-chat-entry] opens the chat, even while assets/js/sr-chat-inquiry.js is still on its way.
   Without JavaScript, or when SR Chat can't be reached, the same buttons are links to the contact form. */
(function () {
  var root = document.documentElement, chat = window.__srChat = { down: false, pending: null }, timer;
  // Where this button leads when there is no chat: its own link, at the form.
  chat.form = function (entry) { return entry.hash ? entry.href : entry.href + '#enquiry-form'; };
  // The chat script has arrived and takes over, with the button that was pressed meanwhile, if any.
  chat.take = function () {
    var entry = chat.pending;
    clearTimeout(timer); chat.pending = null;
    root.classList.remove('sr-chat-wait');
    return entry;
  };
  // The chat script can't be loaded.
  chat.fail = function () {
    var entry = chat.take();
    if (chat.press) return;
    chat.down = true;
    if (entry) location.assign(chat.form(entry));
  };
  document.addEventListener('click', function (event) {
    var entry = event.target.closest && event.target.closest('a[data-sr-chat-entry]');
    if (!entry || chat.down || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (chat.press) { chat.press(entry); return; }
    if (!chat.pending) timer = setTimeout(chat.fail, 15000);
    chat.pending = entry;
    root.classList.add('sr-chat-wait'); // "Opening the chat…", in assets/css/mobile-ux.css
  }, true);
})();
