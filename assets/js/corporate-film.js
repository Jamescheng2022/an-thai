(() => {
  'use strict';

  const dialog = document.querySelector('[data-film-player]');
  const trigger = document.querySelector('[data-film-trigger]');
  if (!dialog?.showModal || !trigger) return;

  const video = dialog.querySelector('video');
  const play = dialog.querySelector('[data-film-play]');
  const sound = dialog.querySelector('[data-film-sound]');
  const seek = dialog.querySelector('[data-film-seek]');
  const error = dialog.querySelector('[data-film-error]');
  const { poster, repeatDays, play: playLabel, pause, mute, unmute } = dialog.dataset;
  const storageKey = 'anthai:corporate-film:shown';
  const repeatInterval = Number(repeatDays) * 24 * 60 * 60 * 1000;
  let playbackAttempt = 0;
  let startTimeout;

  trigger.setAttribute('aria-haspopup', 'dialog');

  function syncControls() {
    play.textContent = video.paused ? playLabel : pause;
    sound.textContent = video.muted ? unmute : mute;
    const ready = Number.isFinite(video.duration) && video.duration > 0;
    seek.disabled = !ready;
    seek.max = ready ? video.duration : 1;
    seek.value = ready ? video.currentTime : 0;
  }

  function stop() {
    playbackAttempt += 1;
    clearTimeout(startTimeout);
    video.pause();
    video.removeAttribute('src');
    video.load();
    syncControls();
  }

  function showPoster(attempt, showError) {
    if (!dialog.open || attempt !== playbackAttempt) return;
    stop();
    error.hidden = !showError;
  }

  function start(automatic) {
    const attempt = ++playbackAttempt;
    clearTimeout(startTimeout);
    error.hidden = true;
    if (!video.hasAttribute('src')) video.src = trigger.href;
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
    syncControls();
    dialog.showModal();
    if (eligibleForAutoplay()) start(automatic);
  }

  function close() {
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
    close();
  });
  video.addEventListener('ended', close);
  video.addEventListener('error', () => {
    if (video.error) showPoster(playbackAttempt, true);
  });
  for (const event of ['play', 'pause', 'volumechange', 'loadedmetadata', 'timeupdate']) {
    video.addEventListener(event, syncControls);
  }
  play.addEventListener('click', () => {
    if (video.paused) start(false);
    else video.pause();
  });
  sound.addEventListener('click', () => {
    video.muted = !video.muted;
  });
  seek.addEventListener('input', () => {
    video.currentTime = Number(seek.value);
  });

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
