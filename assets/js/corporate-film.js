(() => {
  'use strict';

  const dialog = document.querySelector('[data-film-player]');
  const trigger = document.querySelector('[data-film-trigger]');
  if (!dialog?.showModal || !trigger) return;

  const video = dialog.querySelector('video');
  const play = dialog.querySelector('[data-film-play]');
  const error = dialog.querySelector('[data-film-error]');
  const { poster, repeatDays } = dialog.dataset;
  const storageKey = 'anthai:corporate-film:shown';
  const repeatInterval = Number(repeatDays) * 24 * 60 * 60 * 1000;
  let playbackAttempt = 0;
  let startTimeout;

  trigger.setAttribute('aria-haspopup', 'dialog');

  function stop() {
    playbackAttempt += 1;
    clearTimeout(startTimeout);
    video.pause();
    video.removeAttribute('src');
    video.load();
  }

  function showPoster(attempt, showError) {
    if (!dialog.open || attempt !== playbackAttempt) return;
    const restorePlayFocus = document.activeElement === video;
    stop();
    video.controls = false;
    play.hidden = false;
    error.hidden = !showError;
    if (restorePlayFocus) play.focus({ preventScroll: true });
  }

  function start(automatic) {
    const attempt = ++playbackAttempt;
    clearTimeout(startTimeout);
    error.hidden = true;
    video.controls = true;
    if (!video.hasAttribute('src')) video.src = trigger.href;
    if (document.activeElement === play) video.focus({ preventScroll: true });
    play.hidden = true;
    startTimeout = setTimeout(() => showPoster(attempt, !automatic), automatic ? 4500 : 15000);
    video.play().then(() => {
      if (attempt === playbackAttempt) clearTimeout(startTimeout);
    }, () => showPoster(attempt, !automatic));
  }

  function eligibleForAutoplay() {
    const connection = navigator.connection;
    return !matchMedia('(prefers-reduced-motion: reduce)').matches &&
      !matchMedia('(prefers-reduced-data: reduce)').matches &&
      !connection?.saveData &&
      !['slow-2g', '2g', '3g'].includes(connection?.effectiveType) &&
      !(connection?.downlink > 0 && connection.downlink < 1.5);
  }

  function open(automatic) {
    if (dialog.open) return;
    video.poster = poster;
    video.muted = true;
    error.hidden = true;
    video.controls = false;
    play.hidden = false;
    dialog.showModal();
    if (eligibleForAutoplay()) start(automatic);
  }

  function exitFullscreen() {
    if (video.webkitDisplayingFullscreen) {
      video.webkitExitFullscreen();
      return true;
    }
    if (document.fullscreenElement === video) {
      document.exitFullscreen().catch(() => {});
      return true;
    }
    return false;
  }

  function close() {
    exitFullscreen();
    stop();
    dialog.close();
    trigger.focus({ preventScroll: true });
  }

  trigger.addEventListener('click', (event) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey ||
        event.shiftKey || event.altKey) return;
    event.preventDefault();
    recordFirstVisit();
    open(false);
  });
  dialog.querySelector('[data-film-close]').addEventListener('click', close);
  dialog.addEventListener('cancel', (event) => {
    event.preventDefault();
    if (!exitFullscreen()) close();
  });
  video.addEventListener('ended', close);
  video.addEventListener('error', () => {
    if (video.error) showPoster(playbackAttempt, true);
  });
  play.addEventListener('click', () => start(false));

  function recordFirstVisit() {
    try {
      const now = Date.now();
      const last = Number(localStorage.getItem(storageKey));
      if (last > 0 && last <= now && now - last < repeatInterval) return false;
      localStorage.setItem(storageKey, String(now));
      return true;
    } catch {
      // Without persistent storage, avoid prompting on every home visit.
      return false;
    }
  }

  function showOnFirstVisit() {
    if (!document.hidden && !dialog.open && recordFirstVisit()) open(true);
  }

  if (document.readyState === 'complete') showOnFirstVisit();
  else window.addEventListener('load', showOnFirstVisit, { once: true });
})();
