'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');

const labels = {
  en: {
    watch: 'Play film', title: 'Under Load', cover: 'Steel reaction beams above piles at a static load test site',
    close: 'Close film', play: 'Play film', error: 'The film could not load. Select Play to try again.',
    credits: 'Film credits', photoUse: 'Cropped and animated reference photos',
  },
  th: {
    watch: 'เล่นวิดีโอ', title: 'เมื่อฐานรากรับน้ำหนัก', cover: 'คานเหล็กเหนือเสาเข็ม ณ จุดทดสอบรับน้ำหนักแบบสถิต',
    close: 'ปิดวิดีโอ', play: 'เล่นวิดีโอ', error: 'โหลดวิดีโอไม่สำเร็จ กดเล่นเพื่อลองอีกครั้ง',
    credits: 'เครดิตวิดีโอ', photoUse: 'ภาพถ่ายอ้างอิงที่ครอบตัดและทำให้เคลื่อนไหว',
  },
  zh: {
    watch: '播放影片', title: '荷载之下', cover: '静载试验现场的桩基与钢制反力梁',
    close: '关闭影片', play: '播放影片', error: '影片加载失败，请点击播放重试。',
    credits: '影片素材署名', photoUse: '经裁切及动画处理的参考照片',
  },
};

function renderHome(html, language, film) {
  const l = labels[language];
  const video = '/assets/media/' + film.video;
  const poster = '/assets/media/' + film.poster;
  const cover = '/assets/images/static-load-clean.webp';
  return html
    .replace('</head>', '  <link rel="stylesheet" href="/assets/css/corporate-film.css">\n</head>')
    .replace(/<link rel="preload" as="image" href="\/assets\/images\/hero-engineering(?:-small)?\.webp"[^>]*>\s*/g, '')
    .replace('https://an-thai.com/assets/images/hero-engineering-share.jpg', 'https://an-thai.com' + cover)
    .replace('class="hero hero--content-sized"', 'class="hero hero--content-sized corporate-film-hero"')
    .replace(/<!-- corporate-film-hero-fallback -->[\s\S]*?<!-- \/corporate-film-hero-fallback -->/, '')
    .replace('<!-- corporate-film-cover -->', `
      <a class="corporate-film-cover" href="${video}" aria-label="${l.watch}" data-film-trigger>
        <img src="${cover}" alt="${l.cover}" width="560" height="302" fetchpriority="high">
        <span aria-hidden="true">
          <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
        </span>
      </a>`)
    .replace('<!-- corporate-film-credits -->', `
    <details class="corporate-film-credits" id="corporate-film-credits">
      <summary>${l.credits}</summary>
      <p>${l.photoUse} · Crystalswung · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></p>
      <ul>
        <li><a href="https://commons.wikimedia.org/wiki/File:700mm_Diameter_Spun_Piles_Process.png" lang="en">700mm Diameter Spun Piles Process</a></li>
        <li><a href="https://commons.wikimedia.org/wiki/File:Spun_piling_In_Progress.png" lang="en">Spun piling In Progress</a></li>
      </ul>
    </details>`)
    .replace('<!-- corporate-film-player -->', `
    <dialog class="corporate-film" aria-label="${l.title}"
      data-film-player data-poster="${poster}" data-repeat-days="${film.repeatDays}">
      <button type="button" class="corporate-film-close" data-film-close aria-label="${l.close}" autofocus>
        <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m6 6 12 12M18 6 6 18"/></svg>
      </button>
      <div class="corporate-film-screen">
        <video controls muted playsinline preload="none" aria-label="${l.title}"></video>
        <button type="button" class="corporate-film-play" data-film-play aria-label="${l.play}" hidden>
          <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
        </button>
      </div>
      <p data-film-error role="status" hidden>${l.error}</p>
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
    if (!['cover', 'hero-fallback', 'credits', 'player'].every((marker) => html.includes(`<!-- corporate-film-${marker} -->`))) {
      throw new Error(`Corporate film markers missing from ${language} homepage`);
    }
    fs.writeFileSync(homepage, renderHome(html, language, film));
  }
};
