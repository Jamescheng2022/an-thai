/**
 * AN-THAI Engineering — Unified PDF.js Brochure Shelf & Reader
 * - Loads configuration strictly from /assets/data/brochures.json (allowlist by id)
 * - Never accepts arbitrary PDF URLs, file paths, or external origins from query params
 * - Lazy-loads self-hosted Mozilla PDF.js only when a brochure is opened
 */
(function () {
  'use strict';

  var MANIFEST_URL = '/assets/data/brochures.json?v=2026-12-02.1';
  var VALID_ID_RE = /^[a-z0-9-]+$/;
  var ZOOM_STEPS = [0.75, 1.0, 1.25, 1.5, 2.0];

  var UI = {
    EN: {
      sectionEyebrow: 'BROCHURES & CATALOGUES',
      sectionTitle: 'Technical Brochures',
      viewBtn: 'View Brochure',
      downloadBtn: 'Download PDF',
      standaloneBtn: 'Standalone Link',
      shareBtn: 'Share',
      copyLink: 'Copy Link',
      copied: 'Link Copied',
      shareWhatsapp: 'WhatsApp',
      shareLine: 'LINE',
      shareEmail: 'Email',
      pagesUnit: 'pages',
      fileLangLabel: 'Document Language',
      modeScroll: 'Scroll',
      modeSingle: 'Single Page',
      zoomFit: 'Fit',
      zoomOutAria: 'Zoom out',
      zoomInAria: 'Zoom in',
      prevPage: 'Prev',
      nextPage: 'Next',
      pageLabel: 'Page',
      ofLabel: 'of',
      fullscreen: 'Fullscreen',
      exitFullscreen: 'Exit Fullscreen',
      closeReader: 'Close viewer',
      loadingPdf: 'Loading brochure pages...',
      loadFailed: 'Unable to load the interactive viewer on this browser. You can open or download the original PDF directly below.',
      openRawPdf: 'Open Original PDF',
      notFoundTitle: 'Brochure not found',
      notFoundBody: 'The requested brochure identifier is unavailable or invalid. Select an available brochure below.',
      allBrochures: 'All Brochures',
      readerAria: 'PDF brochure reader',
      shareSubjectPrefix: 'AN-THAI Engineering Brochure: '
    },
    ZH: {
      sectionEyebrow: '宣传册与技术资料',
      sectionTitle: '宣传册与产品目录',
      viewBtn: '在线阅读',
      downloadBtn: '下载 PDF',
      standaloneBtn: '独立阅读链接',
      shareBtn: '分享',
      copyLink: '复制链接',
      copied: '已复制链接',
      shareWhatsapp: 'WhatsApp',
      shareLine: 'LINE',
      shareEmail: '邮件分享',
      pagesUnit: '页',
      fileLangLabel: '文件语言',
      modeScroll: '连续滚动',
      modeSingle: '单页翻阅',
      zoomFit: '适应宽度',
      zoomOutAria: '缩小',
      zoomInAria: '放大',
      prevPage: '上一页',
      nextPage: '下一页',
      pageLabel: '第',
      ofLabel: '页 / 共',
      fullscreen: '全屏阅读',
      exitFullscreen: '退出全屏',
      closeReader: '关闭阅读器',
      loadingPdf: '正在加载宣传册页面...',
      loadFailed: '当前浏览器未能加载在线阅读器，请直接打开或下载原始 PDF 文件。',
      openRawPdf: '打开原始 PDF',
      notFoundTitle: '未找到指定宣传册',
      notFoundBody: '请求的宣传册编号无效或暂未开放，请在下方选择已发布的正式宣传册。',
      allBrochures: '全部宣传册',
      readerAria: 'PDF 宣传册在线阅读器',
      shareSubjectPrefix: 'AN-THAI 工程宣传册：'
    },
    TH: {
      sectionEyebrow: 'โบรชัวร์และเอกสารเทคนิค',
      sectionTitle: 'โบรชัวร์และแคตตาล็อก',
      viewBtn: 'อ่านออนไลน์',
      downloadBtn: 'ดาวน์โหลด PDF',
      standaloneBtn: 'ลิงก์อ่านเฉพาะหน้า',
      shareBtn: 'แชร์',
      copyLink: 'คัดลอกลิงก์',
      copied: 'คัดลอกแล้ว',
      shareWhatsapp: 'WhatsApp',
      shareLine: 'LINE',
      shareEmail: 'ส่งอีเมล',
      pagesUnit: 'หน้า',
      fileLangLabel: 'ภาษาเอกสาร',
      modeScroll: 'เลื่อนต่อเนื่อง',
      modeSingle: 'ทีละหน้า',
      zoomFit: 'พอดีความกว้าง',
      zoomOutAria: 'ย่อขนาด',
      zoomInAria: 'ขยายขนาด',
      prevPage: 'ก่อนหน้า',
      nextPage: 'ถัดไป',
      pageLabel: 'หน้า',
      ofLabel: 'จาก',
      fullscreen: 'เต็มหน้าจอ',
      exitFullscreen: 'ออกจากเต็มหน้าจอ',
      closeReader: 'ปิดตัวอ่านเอกสาร',
      loadingPdf: 'กำลังโหลดหน้าโบรชัวร์...',
      loadFailed: 'ไม่สามารถโหลดตัวอ่านออนไลน์ในเบราว์เซอร์นี้ได้ กรุณาเปิดหรือดาวน์โหลดไฟล์ PDF ต้นฉบับด้านล่าง',
      openRawPdf: 'เปิดไฟล์ PDF ต้นฉบับ',
      notFoundTitle: 'ไม่พบโบรชัวร์ที่ระบุ',
      notFoundBody: 'รหัสโบรชัวร์ที่ร้องขอไม่ถูกต้องหรือไม่พร้อมใช้งาน กรุณาเลือกโบรชัวร์ที่เผยแพร่ด้านล่าง',
      allBrochures: 'โบรชัวร์ทั้งหมด',
      readerAria: 'ตัวอ่านโบรชัวร์ PDF',
      shareSubjectPrefix: 'โบรชัวร์ AN-THAI Engineering: '
    }
  };

  function detectLang() {
    var p = window.location.pathname || '';
    if (p.indexOf('/zh/') !== -1 || p === '/zh') return 'ZH';
    if (p.indexOf('/th/') !== -1 || p === '/th') return 'TH';
    var docLang = (document.documentElement && document.documentElement.lang ? document.documentElement.lang : '').toLowerCase();
    if (docLang.indexOf('zh') !== -1) return 'ZH';
    if (docLang.indexOf('th') !== -1) return 'TH';
    return 'EN';
  }

  function langPrefix(lang) {
    if (lang === 'ZH') return '/zh';
    if (lang === 'TH') return '/th';
    return '';
  }

  function str(lang, key) {
    var d = UI[lang] || UI.EN;
    return d[key] !== undefined ? d[key] : (UI.EN[key] || key);
  }

  function pickLoc(obj, lang) {
    if (!obj || typeof obj !== 'object') return '';
    return obj[lang] || obj.EN || '';
  }

  function track(eventName, params) {
    try {
      if (typeof window.ANTHAI_TRACK === 'function') {
        window.ANTHAI_TRACK(eventName, params || {});
      }
    } catch (e) {}
  }

  function esc(v) {
    return String(v == null ? '' : v)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function isSafeAssetPath(value, expectedPrefix, ext) {
    if (typeof value !== 'string') return false;
    if (value.indexOf('..') !== -1 || value.indexOf('\\') !== -1) return false;
    if (value.indexOf(expectedPrefix) !== 0) return false;
    if (ext && value.slice(-ext.length).toLowerCase() !== ext) return false;
    return /^\/[a-zA-Z0-9/_\-.]+$/.test(value);
  }

  var registryPromise = null;
  var pdfjsPromise = null;

  function loadRegistry() {
    if (registryPromise) return registryPromise;
    registryPromise = fetch(MANIFEST_URL, { headers: { Accept: 'application/json' } })
      .then(function (res) {
        if (!res.ok) throw new Error('Manifest load failed: ' + res.status);
        return res.json();
      })
      .then(function (data) {
        var base = data && typeof data.pdfjsBase === 'string' && isSafeAssetPath(data.pdfjsBase, '/assets/vendor/pdfjs/', '')
          ? data.pdfjsBase
          : '/assets/vendor/pdfjs/4.10.38';
        var items = Array.isArray(data && data.brochures) ? data.brochures : [];
        var valid = [];
        var byId = Object.create(null);
        for (var i = 0; i < items.length; i++) {
          var item = items[i];
          if (!item || item.published !== true) continue;
          if (typeof item.id !== 'string' || !VALID_ID_RE.test(item.id)) continue;
          if (!isSafeAssetPath(item.pdf, '/assets/downloads/', '.pdf')) continue;
          if (!isSafeAssetPath(item.thumb, '/assets/images/brochures/', '.webp')) continue;
          valid.push(item);
          byId[item.id] = item;
        }
        return { pdfjsBase: base, brochures: valid, byId: byId };
      });
    return registryPromise;
  }

  function loadPdfJs(pdfjsBase) {
    if (pdfjsPromise) return pdfjsPromise;
    pdfjsPromise = import(pdfjsBase + '/pdf.min.mjs').then(function (mod) {
      if (mod && mod.GlobalWorkerOptions) {
        mod.GlobalWorkerOptions.workerSrc = pdfjsBase + '/pdf.worker.min.mjs';
      }
      return mod;
    }).catch(function (err) {
      pdfjsPromise = null;
      throw err;
    });
    return pdfjsPromise;
  }

  function readerPageUrl(docId, lang) {
    var origin = (window.location && window.location.origin && window.location.origin !== 'null')
      ? window.location.origin
      : 'https://an-thai.com';
    return origin + langPrefix(lang) + '/brochures.html?doc=' + encodeURIComponent(docId);
  }

  function readerRelHref(docId, lang) {
    return langPrefix(lang) + '/brochures.html?doc=' + encodeURIComponent(docId);
  }

  function buildShareLinks(doc, lang) {
    var shareUrl = readerPageUrl(doc.id, lang);
    var docTitle = pickLoc(doc.title, lang);
    var text = docTitle + ' — ' + shareUrl;
    return {
      url: shareUrl,
      whatsapp: 'https://wa.me/?text=' + encodeURIComponent(text),
      line: 'https://social-plugins.line.me/lineit/share?url=' + encodeURIComponent(shareUrl),
      email: 'mailto:?subject=' + encodeURIComponent(str(lang, 'shareSubjectPrefix') + docTitle) + '&body=' + encodeURIComponent(text)
    };
  }

  function renderBrochureCardHtml(doc, lang) {
    var title = pickLoc(doc.title, lang);
    var summary = pickLoc(doc.summary, lang);
    var disclosure = pickLoc(doc.disclosure, lang);
    var fileLangLabel = (doc.fileLanguageLabel && pickLoc(doc.fileLanguageLabel, lang)) || doc.fileLanguage;
    var standaloneHref = readerRelHref(doc.id, lang);
    var metaLine = esc(fileLangLabel) + ' · ' + esc(doc.pages) + ' ' + esc(str(lang, 'pagesUnit')) + ' · ' + esc(doc.fileSize);
    return [
      '<article class="brochure-card" data-brochure-card="' + esc(doc.id) + '">',
        '<a href="' + esc(doc.pdf) + '" class="brochure-thumb" data-brochure-open="' + esc(doc.id) + '" aria-label="' + esc(str(lang, 'viewBtn') + ': ' + title) + '">',
          '<img src="' + esc(doc.thumb) + '" alt="' + esc(title) + '" width="' + esc(doc.thumbWidth || 420) + '" height="' + esc(doc.thumbHeight || 594) + '" loading="lazy" decoding="async" />',
        '</a>',
        '<div class="brochure-card-body">',
          '<div class="brochure-meta">',
            '<span class="tag-pill">' + esc(fileLangLabel) + '</span>',
            '<span class="mono brochure-meta-size">' + esc(doc.pages) + ' ' + esc(str(lang, 'pagesUnit')) + ' · ' + esc(doc.fileSize) + '</span>',
          '</div>',
          '<h3 class="h3">' + esc(title) + '</h3>',
          '<p class="muted brochure-summary">' + esc(summary) + '</p>',
          (disclosure ? '<p class="brochure-disclosure">' + esc(disclosure) + '</p>' : ''),
          '<div class="brochure-actions">',
            '<button type="button" class="btn btn-accent" data-brochure-open="' + esc(doc.id) + '">' + esc(str(lang, 'viewBtn')) + '</button>',
            '<a href="' + esc(doc.pdf) + '" download class="btn btn-outline" data-brochure-download="' + esc(doc.id) + '">' + esc(str(lang, 'downloadBtn')) + '</a>',
            '<a href="' + esc(standaloneHref) + '" class="brochure-ext-link mono" title="' + esc(metaLine) + '">' + esc(str(lang, 'standaloneBtn')) + ' →</a>',
          '</div>',
        '</div>',
      '</article>'
    ].join('');
  }

  function createPdfReader(mountEl, options) {
    var lang = options.lang || 'EN';
    var surface = options.surface || 'modal';
    var isModal = Boolean(options.isModal);
    var onClose = options.onClose || function () {};
    var doc = options.doc;
    var pdfjsBase = options.pdfjsBase;

    var state = {
      pdfDoc: null,
      loadingTask: null,
      fetchController: typeof AbortController === 'function' ? new AbortController() : null,
      numPages: 0,
      currentPage: Math.max(1, parseInt(options.initialPage || '1', 10) || 1),
      viewMode: 'scroll',
      zoomMode: 'fit',
      zoomScale: 1.0,
      destroyed: false,
      observer: null,
      resizeObserver: null,
      resizeTimer: null,
      scrollRaf: 0,
      renderGeneration: 0,
      renderedSlots: Object.create(null),
      activeTasks: Object.create(null),
      shareMenuOpen: false
    };

    var docTitle = pickLoc(doc.title, lang);
    var disclosure = pickLoc(doc.disclosure, lang);
    var fileLangLabel = (doc.fileLanguageLabel && pickLoc(doc.fileLanguageLabel, lang)) || doc.fileLanguage;
    var share = buildShareLinks(doc, lang);
    var standaloneHref = readerRelHref(doc.id, lang);

    mountEl.innerHTML = [
      '<section class="pdf-viewer" role="region" aria-label="' + esc(str(lang, 'readerAria') + ': ' + docTitle) + '">',
        '<div class="pdf-toolbar">',
          '<div class="pdf-toolbar-title">',
            '<div class="pdf-doc-name">' + esc(docTitle) + '</div>',
            '<div class="pdf-doc-sub mono">' + esc(fileLangLabel) + ' · ' + esc(doc.fileSize) + '</div>',
          '</div>',
          '<div class="pdf-toolbar-controls">',
            '<div class="pdf-btn-group" role="group" aria-label="Page navigation">',
              '<button type="button" class="pdf-ctrl-btn" data-pdf-prev="" aria-label="' + esc(str(lang, 'prevPage')) + '">‹</button>',
              '<span class="pdf-page-status mono"><span data-pdf-cur="">1</span> / <span data-pdf-total="">' + esc(doc.pages || '—') + '</span></span>',
              '<button type="button" class="pdf-ctrl-btn" data-pdf-next="" aria-label="' + esc(str(lang, 'nextPage')) + '">›</button>',
            '</div>',
            '<div class="pdf-btn-group" role="group" aria-label="View mode">',
              '<button type="button" class="pdf-ctrl-btn is-active" data-pdf-mode="scroll" aria-pressed="true">' + esc(str(lang, 'modeScroll')) + '</button>',
              '<button type="button" class="pdf-ctrl-btn" data-pdf-mode="single" aria-pressed="false">' + esc(str(lang, 'modeSingle')) + '</button>',
            '</div>',
            '<div class="pdf-btn-group" role="group" aria-label="Zoom controls">',
              '<button type="button" class="pdf-ctrl-btn" data-pdf-zoom="out" aria-label="' + esc(str(lang, 'zoomOutAria')) + '">−</button>',
              '<button type="button" class="pdf-ctrl-btn is-active" data-pdf-zoom="fit" aria-pressed="true">' + esc(str(lang, 'zoomFit')) + '</button>',
              '<button type="button" class="pdf-ctrl-btn" data-pdf-zoom="in" aria-label="' + esc(str(lang, 'zoomInAria')) + '">+</button>',
            '</div>',
            '<button type="button" class="pdf-ctrl-btn" data-pdf-fs="" aria-pressed="false">' + esc(str(lang, 'fullscreen')) + '</button>',
            '<a href="' + esc(doc.pdf) + '" download class="pdf-ctrl-btn pdf-ctrl-accent" data-pdf-download="">' + esc(str(lang, 'downloadBtn')) + '</a>',
            '<div class="pdf-share-wrap">',
              '<button type="button" class="pdf-ctrl-btn" data-pdf-share-toggle="" aria-expanded="false" aria-haspopup="menu">' + esc(str(lang, 'shareBtn')) + ' ▾</button>',
              '<div class="pdf-share-menu" data-pdf-share-menu="" role="menu" hidden>',
                '<button type="button" role="menuitem" class="pdf-share-item" data-pdf-copy="">' + esc(str(lang, 'copyLink')) + '</button>',
                '<a role="menuitem" class="pdf-share-item" href="' + esc(share.whatsapp) + '" target="_blank" rel="noopener noreferrer" data-pdf-share-wa="" data-track-handled="1">' + esc(str(lang, 'shareWhatsapp')) + '</a>',
                '<a role="menuitem" class="pdf-share-item" href="' + esc(share.line) + '" target="_blank" rel="noopener noreferrer nofollow" data-pdf-share-line="" data-track-handled="1">' + esc(str(lang, 'shareLine')) + '</a>',
                '<a role="menuitem" class="pdf-share-item" href="' + esc(share.email) + '" data-pdf-share-email="" data-track-handled="1">' + esc(str(lang, 'shareEmail')) + '</a>',
                (isModal ? '<a role="menuitem" class="pdf-share-item" href="' + esc(standaloneHref) + '">' + esc(str(lang, 'standaloneBtn')) + ' →</a>' : ''),
              '</div>',
            '</div>',
            (isModal ? '<button type="button" class="pdf-ctrl-btn pdf-ctrl-close" data-pdf-close="" aria-label="' + esc(str(lang, 'closeReader')) + '">✕</button>' : ''),
          '</div>',
        '</div>',
        (disclosure ? '<div class="pdf-disclosure">' + esc(disclosure) + '</div>' : ''),
        '<div class="pdf-stage" data-pdf-stage="" tabindex="0">',
          '<div class="pdf-status-msg" data-pdf-status="">' + esc(str(lang, 'loadingPdf')) + '</div>',
          '<div class="pdf-pages" data-pdf-pages=""></div>',
        '</div>',
      '</section>'
    ].join('');

    var viewerEl = mountEl.querySelector('.pdf-viewer');
    var stageEl = mountEl.querySelector('[data-pdf-stage]');
    var pagesEl = mountEl.querySelector('[data-pdf-pages]');
    var statusEl = mountEl.querySelector('[data-pdf-status]');
    var curEl = mountEl.querySelector('[data-pdf-cur]');
    var totalEl = mountEl.querySelector('[data-pdf-total]');
    var prevBtn = mountEl.querySelector('[data-pdf-prev]');
    var nextBtn = mountEl.querySelector('[data-pdf-next]');
    var fsBtn = mountEl.querySelector('[data-pdf-fs]');
    var shareToggle = mountEl.querySelector('[data-pdf-share-toggle]');
    var shareMenu = mountEl.querySelector('[data-pdf-share-menu]');
    var copyBtn = mountEl.querySelector('[data-pdf-copy]');

    function updateNavUi() {
      if (curEl) curEl.textContent = String(state.currentPage);
      if (totalEl && state.numPages) totalEl.textContent = String(state.numPages);
      if (prevBtn) prevBtn.disabled = state.currentPage <= 1;
      if (nextBtn) nextBtn.disabled = state.numPages > 0 && state.currentPage >= state.numPages;

      var modeButtons = mountEl.querySelectorAll('[data-pdf-mode]');
      for (var i = 0; i < modeButtons.length; i++) {
        var b = modeButtons[i];
        var active = b.getAttribute('data-pdf-mode') === state.viewMode;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      }

      var fitBtn = mountEl.querySelector('[data-pdf-zoom="fit"]');
      if (fitBtn) {
        var isFit = state.zoomMode === 'fit';
        fitBtn.classList.toggle('is-active', isFit);
        fitBtn.setAttribute('aria-pressed', isFit ? 'true' : 'false');
        fitBtn.textContent = isFit ? str(lang, 'zoomFit') : Math.round(state.zoomScale * 100) + '%';
      }
    }

    function cancelAllTasks() {
      Object.keys(state.activeTasks).forEach(function (k) {
        try { state.activeTasks[k].cancel(); } catch (e) {}
      });
      state.activeTasks = Object.create(null);
    }

    function getTargetCssWidth(pageViewportWidth) {
      var pad = window.innerWidth < 640 ? 16 : 36;
      var avail = Math.max(260, (stageEl ? stageEl.clientWidth : 720) - pad);
      if (state.zoomMode === 'fit') {
        return Math.min(avail, 920);
      }
      var fitBase = Math.min(avail, 860);
      return Math.max(220, Math.round(fitBase * state.zoomScale));
    }

    function renderPageSlot(pageNum, gen) {
      if (state.destroyed || !state.pdfDoc || gen !== state.renderGeneration) return;
      var slot = pagesEl.querySelector('[data-pdf-page="' + pageNum + '"]');
      if (!slot || state.renderedSlots[pageNum] === gen) return;
      state.renderedSlots[pageNum] = gen;

      state.pdfDoc.getPage(pageNum).then(function (page) {
        if (state.destroyed || gen !== state.renderGeneration) return;
        var baseVp = page.getViewport({ scale: 1 });
        var targetWidth = getTargetCssWidth(baseVp.width);
        var scale = targetWidth / baseVp.width;
        var cssVp = page.getViewport({ scale: scale });

        var dpr = Math.min(window.devicePixelRatio || 1, 2.25);
        var maxCanvasDim = 3200;
        var renderDpr = dpr;
        if (cssVp.width * renderDpr > maxCanvasDim || cssVp.height * renderDpr > maxCanvasDim) {
          renderDpr = Math.min(renderDpr, maxCanvasDim / Math.max(cssVp.width, cssVp.height));
        }
        var renderVp = page.getViewport({ scale: scale * renderDpr });

        var canvas = slot.querySelector('canvas');
        if (!canvas) {
          canvas = document.createElement('canvas');
          canvas.className = 'pdf-canvas';
          slot.appendChild(canvas);
        }
        canvas.width = Math.max(1, Math.floor(renderVp.width));
        canvas.height = Math.max(1, Math.floor(renderVp.height));
        canvas.style.width = Math.round(cssVp.width) + 'px';
        canvas.style.height = Math.round(cssVp.height) + 'px';
        slot.style.width = Math.round(cssVp.width) + 'px';
        slot.style.minHeight = Math.round(cssVp.height) + 'px';

        var ctx = canvas.getContext('2d', { alpha: false });
        if (!ctx) return;
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        if (state.activeTasks[pageNum]) {
          try { state.activeTasks[pageNum].cancel(); } catch (e) {}
        }
        var task = page.render({ canvasContext: ctx, viewport: renderVp });
        state.activeTasks[pageNum] = task;
        return task.promise.then(function () {
          delete state.activeTasks[pageNum];
          slot.classList.add('is-rendered');
          reclaimOffscreenCanvases(state.currentPage);
        }).catch(function (err) {
          delete state.activeTasks[pageNum];
          if (err && err.name === 'RenderingCancelledException') return;
        });
      }).catch(function () {});
    }

    function reclaimOffscreenCanvases(anchorPage) {
      if (state.viewMode !== 'scroll' || state.destroyed) return;
      var keepMin = Math.max(1, anchorPage - 2);
      var keepMax = Math.min(state.numPages, anchorPage + 2);
      var slots = pagesEl.querySelectorAll('.pdf-page-slot');
      for (var i = 0; i < slots.length; i++) {
        var slot = slots[i];
        var p = parseInt(slot.getAttribute('data-pdf-page') || '0', 10);
        if (!p || (p >= keepMin && p <= keepMax)) continue;
        if (state.activeTasks[p]) {
          try { state.activeTasks[p].cancel(); } catch (e) {}
          delete state.activeTasks[p];
        }
        var canvas = slot.querySelector('canvas');
        if (canvas) {
          canvas.width = 0;
          canvas.height = 0;
          canvas.remove();
        }
        slot.classList.remove('is-rendered');
        delete state.renderedSlots[p];
      }
    }

    function syncVisibleScrollState(gen) {
      if (state.destroyed || state.viewMode !== 'scroll' || gen !== state.renderGeneration || !stageEl) return;
      var stageRect = stageEl.getBoundingClientRect();
      if (!stageRect || stageRect.height <= 0) return;
      var slots = pagesEl.querySelectorAll('.pdf-page-slot');
      var bestPage = state.currentPage;
      var bestOverlap = -1;
      var visiblePages = [];
      for (var i = 0; i < slots.length; i++) {
        var slot = slots[i];
        var p = parseInt(slot.getAttribute('data-pdf-page') || '0', 10);
        if (!p) continue;
        var rect = slot.getBoundingClientRect();
        var overlap = Math.min(rect.bottom, stageRect.bottom) - Math.max(rect.top, stageRect.top);
        if (overlap > 0) {
          visiblePages.push(p);
          if (overlap > bestOverlap) {
            bestOverlap = overlap;
            bestPage = p;
          }
        }
      }
      if (bestOverlap > 0 && bestPage !== state.currentPage) {
        state.currentPage = bestPage;
        updateNavUi();
      }
      var anchor = bestOverlap > 0 ? bestPage : state.currentPage;
      reclaimOffscreenCanvases(anchor);
      for (var k = 0; k < visiblePages.length; k++) {
        renderPageSlot(visiblePages[k], gen);
      }
      if (anchor - 1 >= 1) renderPageSlot(anchor - 1, gen);
      if (anchor + 1 <= state.numPages) renderPageSlot(anchor + 1, gen);
    }

    function onStageScroll() {
      if (state.destroyed || state.viewMode !== 'scroll') return;
      if (state.scrollRaf) return;
      var scheduleFrame = typeof window.requestAnimationFrame === 'function'
        ? window.requestAnimationFrame
        : function (fn) { return setTimeout(fn, 16); };
      state.scrollRaf = scheduleFrame(function () {
        state.scrollRaf = 0;
        syncVisibleScrollState(state.renderGeneration);
      });
    }

    function setupScrollObserver(gen) {
      if (state.observer) {
        state.observer.disconnect();
        state.observer = null;
      }
      if (typeof IntersectionObserver !== 'function') {
        syncVisibleScrollState(gen);
        return;
      }
      state.observer = new IntersectionObserver(function (entries) {
        if (state.destroyed || gen !== state.renderGeneration) return;
        for (var i = 0; i < entries.length; i++) {
          var ent = entries[i];
          if (!ent.isIntersecting) continue;
          var pageNum = parseInt(ent.target.getAttribute('data-pdf-page') || '0', 10);
          if (!pageNum) continue;
          if (Math.abs(pageNum - state.currentPage) <= 2) {
            renderPageSlot(pageNum, gen);
          }
          if (pageNum + 1 <= state.numPages && Math.abs((pageNum + 1) - state.currentPage) <= 2) {
            renderPageSlot(pageNum + 1, gen);
          }
        }
      }, { root: stageEl, rootMargin: '240px 0px', threshold: [0.05] });

      var slots = pagesEl.querySelectorAll('.pdf-page-slot');
      for (var j = 0; j < slots.length; j++) state.observer.observe(slots[j]);
    }

    function rebuildLayout(scrollToTargetPage) {
      if (state.destroyed || !state.pdfDoc) return;
      cancelAllTasks();
      state.renderGeneration += 1;
      var gen = state.renderGeneration;
      state.renderedSlots = Object.create(null);
      pagesEl.innerHTML = '';
      if (state.observer) {
        state.observer.disconnect();
        state.observer = null;
      }

      if (state.currentPage < 1) state.currentPage = 1;
      if (state.currentPage > state.numPages) state.currentPage = state.numPages;

      state.pdfDoc.getPage(state.viewMode === 'single' ? state.currentPage : 1).then(function (samplePage) {
        if (state.destroyed || gen !== state.renderGeneration) return;
        var vp = samplePage.getViewport({ scale: 1 });
        var slotW = getTargetCssWidth(vp.width);
        var slotH = Math.round(slotW * (vp.height / vp.width));

        if (state.viewMode === 'single') {
          var singleSlot = document.createElement('div');
          singleSlot.className = 'pdf-page-slot';
          singleSlot.setAttribute('data-pdf-page', String(state.currentPage));
          singleSlot.style.width = slotW + 'px';
          singleSlot.style.minHeight = slotH + 'px';
          pagesEl.appendChild(singleSlot);
          renderPageSlot(state.currentPage, gen);
          if (stageEl) stageEl.scrollTop = 0;
        } else {
          for (var p = 1; p <= state.numPages; p++) {
            var slot = document.createElement('div');
            slot.className = 'pdf-page-slot';
            slot.setAttribute('data-pdf-page', String(p));
            slot.style.width = slotW + 'px';
            slot.style.minHeight = slotH + 'px';
            var badge = document.createElement('span');
            badge.className = 'pdf-page-badge mono';
            badge.textContent = p + ' / ' + state.numPages;
            slot.appendChild(badge);
            pagesEl.appendChild(slot);
          }
          if (scrollToTargetPage && stageEl) {
            var targetSlot = pagesEl.querySelector('[data-pdf-page="' + state.currentPage + '"]');
            if (targetSlot) {
              stageEl.scrollTop = Math.max(0, targetSlot.offsetTop - pagesEl.offsetTop);
            }
          }
          setupScrollObserver(gen);
          renderPageSlot(state.currentPage, gen);
          if (state.currentPage - 1 >= 1) renderPageSlot(state.currentPage - 1, gen);
          if (state.currentPage + 1 <= state.numPages) renderPageSlot(state.currentPage + 1, gen);
        }
        updateNavUi();
      }).catch(function () {});
    }

    function goToPage(pageNum) {
      if (!state.numPages) return;
      var next = Math.max(1, Math.min(state.numPages, pageNum));
      state.currentPage = next;
      updateNavUi();
      if (state.viewMode === 'single') {
        rebuildLayout(false);
      } else {
        var slot = pagesEl.querySelector('[data-pdf-page="' + next + '"]');
        if (slot && typeof slot.scrollIntoView === 'function') {
          slot.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
        renderPageSlot(next, state.renderGeneration);
      }
    }

    function stepZoom(delta) {
      var cur = state.zoomMode === 'fit' ? 1.0 : state.zoomScale;
      var next = cur;
      if (delta > 0) {
        for (var i = 0; i < ZOOM_STEPS.length; i++) {
          if (ZOOM_STEPS[i] > cur + 0.01) { next = ZOOM_STEPS[i]; break; }
        }
        if (next === cur) next = ZOOM_STEPS[ZOOM_STEPS.length - 1];
      } else {
        for (var j = ZOOM_STEPS.length - 1; j >= 0; j--) {
          if (ZOOM_STEPS[j] < cur - 0.01) { next = ZOOM_STEPS[j]; break; }
        }
        if (next === cur) next = ZOOM_STEPS[0];
      }
      state.zoomMode = 'manual';
      state.zoomScale = next;
      rebuildLayout(true);
    }

    function syncFullscreenUi() {
      var active = Boolean(document.fullscreenElement === viewerEl || viewerEl.classList.contains('is-fullscreen-fallback'));
      if (fsBtn) {
        fsBtn.setAttribute('aria-pressed', active ? 'true' : 'false');
        fsBtn.textContent = active ? str(lang, 'exitFullscreen') : str(lang, 'fullscreen');
      }
    }

    function toggleFullscreen() {
      if (document.fullscreenElement === viewerEl) {
        if (typeof document.exitFullscreen === 'function') {
          document.exitFullscreen().catch(function () {});
        }
        viewerEl.classList.remove('is-fullscreen-fallback');
        syncFullscreenUi();
        return;
      }
      if (viewerEl.classList.contains('is-fullscreen-fallback')) {
        viewerEl.classList.remove('is-fullscreen-fallback');
        syncFullscreenUi();
        rebuildLayout(true);
        return;
      }
      if (typeof viewerEl.requestFullscreen === 'function') {
        viewerEl.requestFullscreen().then(function () {
          syncFullscreenUi();
        }).catch(function () {
          viewerEl.classList.add('is-fullscreen-fallback');
          syncFullscreenUi();
          rebuildLayout(true);
        });
      } else {
        viewerEl.classList.add('is-fullscreen-fallback');
        syncFullscreenUi();
        rebuildLayout(true);
      }
    }

    function setShareOpen(open) {
      state.shareMenuOpen = open;
      if (shareToggle) shareToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (shareMenu) shareMenu.hidden = !open;
    }

    function showFailureFallback() {
      if (!statusEl) return;
      statusEl.hidden = false;
      statusEl.className = 'pdf-status-msg is-error';
      statusEl.innerHTML = [
        '<p style="margin:0 0 12px;">' + esc(str(lang, 'loadFailed')) + '</p>',
        '<div style="display:flex;flex-wrap:wrap;justify-content:center;gap:10px;">',
          '<a href="' + esc(doc.pdf) + '" target="_blank" rel="noopener" class="btn btn-accent">' + esc(str(lang, 'openRawPdf')) + '</a>',
          '<a href="' + esc(doc.pdf) + '" download class="btn btn-outline" data-pdf-fallback-dl="">' + esc(str(lang, 'downloadBtn')) + '</a>',
        '</div>'
      ].join('');
      var fbDl = statusEl.querySelector('[data-pdf-fallback-dl]');
      if (fbDl) {
        fbDl.addEventListener('click', function () {
          track('brochure_download', { doc_id: doc.id, unit: doc.unit, file_lang: doc.fileLanguage, ui_lang: lang, surface: surface + '_fallback' });
        });
      }
    }

    function onDocClick(e) {
      if (state.shareMenuOpen && !e.target.closest('.pdf-share-wrap')) {
        setShareOpen(false);
      }
    }
    function getFocusableElements() {
      var nodes = viewerEl.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])');
      var list = [];
      for (var i = 0; i < nodes.length; i++) {
        var el = nodes[i];
        if (el.offsetParent !== null || el === document.activeElement) list.push(el);
      }
      return list;
    }

    function onDocKeydown(e) {
      if (state.destroyed) return;
      if (isModal && e.key === 'Tab') {
        var focusables = getFocusableElements();
        if (focusables.length === 0) {
          e.preventDefault();
          return;
        }
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        var inside = viewerEl.contains(document.activeElement);
        if (e.shiftKey) {
          if (!inside || document.activeElement === first) {
            e.preventDefault();
            last.focus();
          }
        } else if (!inside || document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
        return;
      }
      if (e.key === 'Escape') {
        if (state.shareMenuOpen) { setShareOpen(false); return; }
        if (viewerEl.classList.contains('is-fullscreen-fallback')) {
          viewerEl.classList.remove('is-fullscreen-fallback');
          syncFullscreenUi();
          rebuildLayout(true);
          return;
        }
        if (isModal && document.fullscreenElement !== viewerEl) onClose();
      } else if (e.key === 'ArrowLeft' && (!e.target || e.target.tagName !== 'INPUT')) {
        if (state.currentPage > 1) goToPage(state.currentPage - 1);
      } else if (e.key === 'ArrowRight' && (!e.target || e.target.tagName !== 'INPUT')) {
        if (state.currentPage < state.numPages) goToPage(state.currentPage + 1);
      }
    }
    function onFsChange() {
      syncFullscreenUi();
      rebuildLayout(true);
    }

    function onMountClick(e) {
      var target = e.target.closest('button, a');
      if (!target) return;
      if (target.hasAttribute('data-pdf-close')) {
        onClose();
      } else if (target.hasAttribute('data-pdf-prev')) {
        goToPage(state.currentPage - 1);
      } else if (target.hasAttribute('data-pdf-next')) {
        goToPage(state.currentPage + 1);
      } else if (target.hasAttribute('data-pdf-mode')) {
        var nextMode = target.getAttribute('data-pdf-mode');
        if (nextMode === 'scroll' || nextMode === 'single') {
          state.viewMode = nextMode;
          rebuildLayout(true);
        }
      } else if (target.hasAttribute('data-pdf-zoom')) {
        var action = target.getAttribute('data-pdf-zoom');
        if (action === 'in') stepZoom(1);
        else if (action === 'out') stepZoom(-1);
        else if (action === 'fit') { state.zoomMode = 'fit'; state.zoomScale = 1.0; rebuildLayout(true); }
      } else if (target.hasAttribute('data-pdf-fs')) {
        toggleFullscreen();
      } else if (target.hasAttribute('data-pdf-download')) {
        track('brochure_download', { doc_id: doc.id, unit: doc.unit, file_lang: doc.fileLanguage, ui_lang: lang, surface: surface });
      } else if (target.hasAttribute('data-pdf-share-toggle')) {
        e.stopPropagation();
        setShareOpen(!state.shareMenuOpen);
      } else if (target.hasAttribute('data-pdf-copy')) {
        if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
          navigator.clipboard.writeText(share.url).catch(function () {});
        }
        if (copyBtn) {
          copyBtn.textContent = str(lang, 'copied');
          setTimeout(function () { if (!state.destroyed && copyBtn) copyBtn.textContent = str(lang, 'copyLink'); }, 1800);
        }
      } else if (target.hasAttribute('data-pdf-share-wa')) {
        track('whatsapp_click', { source: 'brochure_share', doc_id: doc.id });
        setShareOpen(false);
      } else if (target.hasAttribute('data-pdf-share-email')) {
        track('email_click', { source: 'brochure_share', doc_id: doc.id });
        setShareOpen(false);
      } else if (target.hasAttribute('data-pdf-share-line')) {
        track('contact_click', { channel: 'line_share', doc_id: doc.id });
        setShareOpen(false);
      }
    }

    mountEl.addEventListener('click', onMountClick);

    document.addEventListener('click', onDocClick);
    document.addEventListener('keydown', onDocKeydown);
    document.addEventListener('fullscreenchange', onFsChange);
    if (stageEl) stageEl.addEventListener('scroll', onStageScroll, { passive: true });

    if (typeof ResizeObserver === 'function' && stageEl) {
      var lastW = stageEl.clientWidth;
      state.resizeObserver = new ResizeObserver(function () {
        if (state.destroyed || !state.pdfDoc) return;
        var w = stageEl.clientWidth;
        if (Math.abs(w - lastW) < 12) return;
        lastW = w;
        clearTimeout(state.resizeTimer);
        state.resizeTimer = setTimeout(function () {
          if (state.zoomMode === 'fit') rebuildLayout(true);
        }, 140);
      });
      state.resizeObserver.observe(stageEl);
    }

    updateNavUi();
    track('brochure_view', { doc_id: doc.id, unit: doc.unit, file_lang: doc.fileLanguage, ui_lang: lang, surface: surface });

    Promise.all([
      loadPdfJs(pdfjsBase),
      fetch(doc.pdf, state.fetchController ? { signal: state.fetchController.signal } : undefined).then(function (res) {
        if (!res.ok) throw new Error('PDF fetch failed: ' + res.status);
        return res.arrayBuffer();
      })
    ]).then(function (results) {
      if (state.destroyed) return null;
      var pdfjsLib = results[0];
      var buf = results[1];
      var loadingTask = pdfjsLib.getDocument({
        data: new Uint8Array(buf),
        standardFontDataUrl: pdfjsBase + '/standard_fonts/'
      });
      state.loadingTask = loadingTask;
      return loadingTask.promise;
    }).then(function (pdfDoc) {
      if (state.destroyed) {
        if (pdfDoc && typeof pdfDoc.destroy === 'function') {
          try {
            var pdd = pdfDoc.destroy();
            if (pdd && typeof pdd.catch === 'function') pdd.catch(function () {});
          } catch (e) {}
        }
        state.loadingTask = null;
        return;
      }
      if (!pdfDoc) return;
      state.loadingTask = null;
      state.pdfDoc = pdfDoc;
      state.numPages = pdfDoc.numPages;
      if (statusEl) statusEl.hidden = true;
      rebuildLayout(state.currentPage > 1);
    }).catch(function () {
      if (state.loadingTask && typeof state.loadingTask.destroy === 'function') {
        try {
          var dt = state.loadingTask.destroy();
          if (dt && typeof dt.catch === 'function') dt.catch(function () {});
        } catch (e) {}
      }
      state.loadingTask = null;
      if (!state.destroyed) showFailureFallback();
    });

    return {
      destroy: function () {
        state.destroyed = true;
        if (state.fetchController) {
          try { state.fetchController.abort(); } catch (e) {}
          state.fetchController = null;
        }
        cancelAllTasks();
        clearTimeout(state.resizeTimer);
        if (state.scrollRaf && typeof window.cancelAnimationFrame === 'function') {
          window.cancelAnimationFrame(state.scrollRaf);
        }
        state.scrollRaf = 0;
        if (state.observer) state.observer.disconnect();
        if (state.resizeObserver) state.resizeObserver.disconnect();
        document.removeEventListener('click', onDocClick);
        document.removeEventListener('keydown', onDocKeydown);
        document.removeEventListener('fullscreenchange', onFsChange);
        mountEl.removeEventListener('click', onMountClick);
        if (stageEl) stageEl.removeEventListener('scroll', onStageScroll);
        if (document.fullscreenElement === viewerEl && typeof document.exitFullscreen === 'function') {
          document.exitFullscreen().catch(function () {});
        }
        if (state.loadingTask && typeof state.loadingTask.destroy === 'function') {
          try {
            var dt2 = state.loadingTask.destroy();
            if (dt2 && typeof dt2.catch === 'function') dt2.catch(function () {});
          } catch (e) {}
          state.loadingTask = null;
        }
        if (state.pdfDoc && typeof state.pdfDoc.destroy === 'function') {
          try {
            var pd = state.pdfDoc.destroy();
            if (pd && typeof pd.catch === 'function') pd.catch(function () {});
          } catch (e) {}
          state.pdfDoc = null;
        }
        mountEl.innerHTML = '';
      }
    };
  }

  function init() {
    var lang = detectLang();
    var modalBackdrop = null;
    var activeModalReader = null;
    var activeInlineReader = null;
    var lastTrigger = null;

    function closeModal() {
      if (activeModalReader) {
        activeModalReader.destroy();
        activeModalReader = null;
      }
      if (modalBackdrop) {
        modalBackdrop.classList.remove('is-open');
        modalBackdrop.setAttribute('aria-hidden', 'true');
      }
      document.body.classList.remove('pdf-modal-open');
      if (lastTrigger && typeof lastTrigger.focus === 'function') {
        try { lastTrigger.focus(); } catch (e) {}
      }
      lastTrigger = null;
    }

    function openModal(doc, registry, triggerEl) {
      if (!modalBackdrop) {
        modalBackdrop = document.createElement('div');
        modalBackdrop.className = 'pdf-modal-backdrop';
        modalBackdrop.setAttribute('role', 'dialog');
        modalBackdrop.setAttribute('aria-modal', 'true');
        modalBackdrop.setAttribute('aria-label', str(lang, 'readerAria'));
        modalBackdrop.setAttribute('aria-hidden', 'true');
        modalBackdrop.innerHTML = '<div class="pdf-modal-shell" data-pdf-modal-mount=""></div>';
        modalBackdrop.addEventListener('click', function (e) {
          if (e.target === modalBackdrop) closeModal();
        });
        document.body.appendChild(modalBackdrop);
      }
      if (activeModalReader) {
        activeModalReader.destroy();
        activeModalReader = null;
      }
      lastTrigger = triggerEl || document.activeElement;
      document.body.classList.add('pdf-modal-open');
      modalBackdrop.classList.add('is-open');
      modalBackdrop.setAttribute('aria-hidden', 'false');
      var mount = modalBackdrop.querySelector('[data-pdf-modal-mount]');
      activeModalReader = createPdfReader(mount, {
        doc: doc,
        pdfjsBase: registry.pdfjsBase,
        lang: lang,
        surface: 'modal',
        isModal: true,
        onClose: closeModal
      });
      var closeBtn = mount.querySelector('[data-pdf-close]');
      if (closeBtn && typeof closeBtn.focus === 'function') {
        try { closeBtn.focus(); } catch (e) {}
      }
    }

    loadRegistry().then(function (registry) {
      // 1. Populate dynamic unit brochure shelves (and keep empty units hidden)
      var shelves = document.querySelectorAll('[data-brochure-unit]');
      for (var i = 0; i < shelves.length; i++) {
        var shelf = shelves[i];
        var unit = shelf.getAttribute('data-brochure-unit') || '';
        var matches = registry.brochures.filter(function (b) { return b.unit === unit; });
        var grid = shelf.querySelector('[data-brochure-grid]');
        if (matches.length === 0) {
          shelf.hidden = true;
          if (grid) grid.innerHTML = '';
          continue;
        }
        shelf.hidden = false;
        if (grid) {
          grid.innerHTML = matches.map(function (b) { return renderBrochureCardHtml(b, lang); }).join('');
        }
      }

      // 2. Standalone /brochures.html reader or index
      var standaloneMount = document.getElementById('pdfViewerMount');
      var indexMount = document.getElementById('brochuresIndexGrid');
      var alertMount = document.getElementById('brochuresAlertMount');
      if (standaloneMount || indexMount) {
        var params = new URLSearchParams(window.location.search);
        var rawDoc = params.get('doc');
        var rawPage = params.get('page');
        var validDoc = (rawDoc && VALID_ID_RE.test(rawDoc) && Object.prototype.hasOwnProperty.call(registry.byId, rawDoc))
          ? registry.byId[rawDoc]
          : null;

        if (rawDoc && !validDoc && alertMount) {
          alertMount.className = 'notice-box is-err';
          alertMount.innerHTML = '<strong>' + esc(str(lang, 'notFoundTitle')) + '</strong><div style="margin-top:4px;">' + esc(str(lang, 'notFoundBody')) + '</div>';
          alertMount.hidden = false;
        }

        if (validDoc && standaloneMount) {
          if (activeInlineReader) activeInlineReader.destroy();
          standaloneMount.hidden = false;
          activeInlineReader = createPdfReader(standaloneMount, {
            doc: validDoc,
            pdfjsBase: registry.pdfjsBase,
            lang: lang,
            surface: 'standalone',
            isModal: false,
            initialPage: rawPage
          });
          var switcher = document.getElementById('brochuresSwitcher');
          if (switcher) {
            switcher.hidden = false;
            switcher.innerHTML = '<a href="' + esc(langPrefix(lang) + '/brochures.html') + '" class="btn btn-outline" style="padding:6px 11px;font-size:11px;">← ' + esc(str(lang, 'allBrochures')) + '</a>'
              + registry.brochures.map(function (b) {
                var isCur = b.id === validDoc.id;
                return '<a href="' + esc(readerRelHref(b.id, lang)) + '" class="filter-btn"' + (isCur ? ' aria-pressed="true"' : '') + '>' + esc(pickLoc(b.title, lang)) + '</a>';
              }).join('');
          }
        } else if (standaloneMount) {
          standaloneMount.hidden = true;
        }

        if (indexMount) {
          indexMount.hidden = Boolean(validDoc);
          if (!validDoc) {
            indexMount.innerHTML = registry.brochures.map(function (b) { return renderBrochureCardHtml(b, lang); }).join('');
          }
        }
      }

      // 3. Global delegated click handlers for View Brochure & Download PDF cards
      document.addEventListener('click', function (e) {
        var openTrigger = e.target.closest('[data-brochure-open]');
        if (openTrigger) {
          var openId = openTrigger.getAttribute('data-brochure-open') || '';
          if (VALID_ID_RE.test(openId) && Object.prototype.hasOwnProperty.call(registry.byId, openId)) {
            if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
            e.preventDefault();
            openModal(registry.byId[openId], registry, openTrigger);
          }
          return;
        }
        var dlTrigger = e.target.closest('[data-brochure-download]');
        if (dlTrigger) {
          var dlId = dlTrigger.getAttribute('data-brochure-download') || '';
          if (VALID_ID_RE.test(dlId) && Object.prototype.hasOwnProperty.call(registry.byId, dlId)) {
            var doc = registry.byId[dlId];
            track('brochure_download', { doc_id: doc.id, unit: doc.unit, file_lang: doc.fileLanguage, ui_lang: lang, surface: 'card' });
          }
        }
      });
    }).catch(function () {
      // Static fallback links remain fully usable when manifest cannot be fetched.
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
