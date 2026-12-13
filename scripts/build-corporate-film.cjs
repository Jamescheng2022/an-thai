'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');

const labels = {
  en: {
    watch: 'Watch the company film', title: 'Under Load · AN-THAI Engineering',
    close: 'Close', play: 'Play', pause: 'Pause', unmute: 'Turn sound on', mute: 'Mute',
    seek: 'Playback position', error: 'The film could not load. Select Play to try again.',
    credits: 'Photo credits', photoUse: 'Cropped and animated reference photos',
  },
  th: {
    watch: 'ชมวิดีโอแนะนำบริษัท', title: 'เมื่อฐานรากรับน้ำหนัก · AN-THAI Engineering',
    close: 'ปิด', play: 'เล่น', pause: 'หยุดชั่วคราว', unmute: 'เปิดเสียง', mute: 'ปิดเสียง',
    seek: 'ตำแหน่งการเล่น', error: 'โหลดวิดีโอไม่สำเร็จ กดเล่นเพื่อลองอีกครั้ง',
    credits: 'เครดิตภาพถ่าย', photoUse: 'ภาพถ่ายอ้างอิงที่ครอบตัดและทำให้เคลื่อนไหว',
  },
  zh: {
    watch: '观看安泰宣传片', title: '荷载之下 · 安泰工程',
    close: '关闭', play: '播放', pause: '暂停', unmute: '开启声音', mute: '静音',
    seek: '播放进度', error: '影片加载失败，请点击播放重试。',
    credits: '照片来源', photoUse: '经裁切及动画处理的参考照片',
  },
};

function renderHome(html, language, film) {
  const l = labels[language];
  const video = '/assets/media/' + film.video;
  const poster = '/assets/media/' + film.poster;
  return html
    .replace('</head>', '  <link rel="stylesheet" href="/assets/css/corporate-film.css">\n</head>')
    .replace('<!-- corporate-film-trigger -->',
      `<a class="btn btn-ghost-light corporate-film-trigger" href="${video}" data-film-trigger>${l.watch}</a>`)
    .replace('<!-- corporate-film-player -->', `
    <dialog class="corporate-film" aria-labelledby="corporate-film-title"
      data-film-player data-poster="${poster}" data-repeat-days="${film.repeatDays}"
      data-play="${l.play}" data-pause="${l.pause}" data-unmute="${l.unmute}" data-mute="${l.mute}">
      <header class="corporate-film-heading">
        <h2 id="corporate-film-title">${l.title}</h2>
        <button type="button" data-film-close autofocus>${l.close}</button>
      </header>
      <video muted playsinline preload="none" aria-labelledby="corporate-film-title"></video>
      <div class="corporate-film-controls">
        <button type="button" data-film-play>${l.play}</button>
        <button type="button" data-film-sound>${l.unmute}</button>
        <input type="range" data-film-seek aria-label="${l.seek}" min="0" max="1" step="0.1" value="0" disabled>
      </div>
      <p data-film-error role="status" hidden>${l.error}</p>
      <details class="corporate-film-credits">
        <summary>${l.credits}</summary>
        <p>${l.photoUse} · Crystalswung · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></p>
        <ul>
          <li><a href="https://commons.wikimedia.org/wiki/File:700mm_Diameter_Spun_Piles_Process.png" lang="en">700mm Diameter Spun Piles Process</a></li>
          <li><a href="https://commons.wikimedia.org/wiki/File:Spun_piling_In_Progress.png" lang="en">Spun piling In Progress</a></li>
        </ul>
      </details>
    </dialog>
    <script defer src="/assets/js/corporate-film.js"></script>`);
}

module.exports = function buildCorporateFilm(root, output, film) {
  if (!film?.enabled) return;
  if (!/^[a-z0-9-]+\.mp4$/.test(film.video) || !/^[a-z0-9-]+\.webp$/.test(film.poster) ||
      !/^[a-f0-9]{64}$/.test(film.sha256) ||
      !Number.isSafeInteger(film.repeatDays) || film.repeatDays < 1) {
    throw new Error('Invalid corporate film configuration');
  }
  const source = path.join(root, 'content', 'media');
  const video = fs.readFileSync(path.join(source, film.video));
  if (createHash('sha256').update(video).digest('hex') !== film.sha256) {
    throw new Error('Corporate film SHA-256 mismatch');
  }
  const media = path.join(output, 'assets', 'media');
  fs.mkdirSync(media, { recursive: true });
  fs.writeFileSync(path.join(media, film.video), video);
  fs.copyFileSync(path.join(source, film.poster), path.join(media, film.poster));
  for (const language of Object.keys(labels)) {
    const homepage = path.join(output, language === 'en' ? '' : language, 'index.html');
    const html = fs.readFileSync(homepage, 'utf8');
    if (!html.includes('<!-- corporate-film-trigger -->') || !html.includes('<!-- corporate-film-player -->')) {
      throw new Error(`Corporate film markers missing from ${language} homepage`);
    }
    fs.writeFileSync(homepage, renderHome(html, language, film));
  }
};
