/**
 * AN-THAI Engineering V1.0 — Production Site Controller
 * Fixes & enhancements:
 * - Preserves nested routes (/cases/*, /insights/*) during language switching (Codex P2 #2)
 * - Maps ?type=...&category=...&route=... query params onto BOTH #contactScopeForm and #deskDrawer (Codex P2 #1)
 * - Checks GET /api/inquiry readiness before rendering "Submit Inquiry"; keeps honest Email/WhatsApp/Copy Brief active when unconfigured
 * - Never fabricates email delivery or live AI chat availability
 */
(function () {
  'use strict';

  if (document.documentElement && document.documentElement.classList) {
    document.documentElement.classList.add('js');
  }

  window.ANTHAI_CONFIG = window.ANTHAI_CONFIG || {
    inquiryEndpoint: '/api/enquiry',
    directEmail: 'info@an-thai.com',
    directPhone: '+66 90 292 1749',
    sourceRating: {
      bridgeEndpoint: '/api/sr-bridge',
      apiBaseUrl: '',
      workspaceKey: 'an-thai-th',
      callerKind: 'an_thai_v1_1',
      mockFallback: false
    }
  };
  window.ANTHAI_FEATURES = window.ANTHAI_FEATURES || { aiCustomerService: false };

  function aiCustomerServiceEnabled() {
    return window.ANTHAI_FEATURES.aiCustomerService === true;
  }

  window.ANTHAI_PENDING_TRACK = window.ANTHAI_PENDING_TRACK || [];

  function hasAnalyticsConsent() {
    if (window.ANTHAI_GA_CONSENT === 'denied') return false;
    if (window.ANTHAI_GA_CONSENT === 'granted') return true;
    try {
      var stored = window.localStorage ? window.localStorage.getItem('ga4_analytics_consent_v1') : null;
      if (stored === 'granted') return true;
      if (stored === 'denied') return false;
    } catch (e) {}
    var hasLoader = typeof document.getElementById === 'function' && Boolean(document.getElementById('ga4-loader'));
    return !hasLoader && typeof window.gtag === 'function';
  }

  function dispatchTrackItem(item) {
    if (!item || typeof item.event !== 'string') return true;
    if (!hasAnalyticsConsent()) return true;
    if (typeof window.gtag !== 'function' || window.ANTHAI_GA_READY === false) return false;
    try {
      window.gtag('event', item.event, item.params || {});
    } catch (e) {
      return false;
    }
    if (typeof item.onSent === 'function') {
      try { item.onSent(); } catch (e) {}
    }
    return true;
  }

  window.ANTHAI_FLUSH_TRACK = function () {
    var q = window.ANTHAI_PENDING_TRACK;
    if (!Array.isArray(q) || !q.length) return;
    if (!hasAnalyticsConsent()) {
      q.length = 0;
      return;
    }
    var batch = q.splice(0, q.length);
    var failed = [];
    for (var i = 0; i < batch.length; i++) {
      if (!dispatchTrackItem(batch[i])) failed.push(batch[i]);
    }
    if (failed.length) {
      Array.prototype.unshift.apply(q, failed);
      if (q.length > 20) q.length = 20;
    }
  };

  window.ANTHAI_TRACK = function (eventName, params, onSent) {
    if (!hasAnalyticsConsent()) return;
    var item = { event: String(eventName || ''), params: params || {}, onSent: onSent };
    if (!dispatchTrackItem(item)) {
      if (window.ANTHAI_PENDING_TRACK.length < 20) window.ANTHAI_PENDING_TRACK.push(item);
    }
  };

  var I18N = window.ANTHAI_I18N || { EN: {} };
  var state = { lang: 'EN', adapterMode: 'unconfigured', isMock: false, sessionStatus: '', assignedStaffLabel: '', requestId: '', inquiryApiConfigured: false, sessionId: '', lastFocused: null, pollTimer: null, pollGeneration: 0, transcriptRenderGen: 0, isPollingInFlight: false, uiGeneration: 0, lastPosts: [], postsIsMock: false, isLiveSending: false, isContactSubmitting: false, pendingLiveMsg: null, pendingContactFollowUp: null, drawerMenuOpen: false };

  function removeAiCustomerServiceUi() {
    if (aiCustomerServiceEnabled()) return;
    ['#deskDrawer', '.bottom-bar', '.desk-btn', '#fieldUpdatesSection', '[data-open-desk]'].forEach(function (selector) {
      document.querySelectorAll(selector).forEach(function (node) {
        if (node.parentNode) node.parentNode.removeChild(node);
      });
    });
  }
  removeAiCustomerServiceUi();

  function makeClientUuid() {
    try {
      if (window.crypto && typeof window.crypto.randomUUID === 'function') return window.crypto.randomUUID();
    } catch (e) {}
    return '00000000-0000-4000-8000-' + Date.now().toString(16).padStart(12, '0').slice(-12);
  }

  function detectInitialLang() {
    var p = window.location.pathname || '';
    if (p.indexOf('/zh/') !== -1 || p === '/zh') return 'ZH';
    if (p.indexOf('/th/') !== -1 || p === '/th') return 'TH';
    var docLang = (document.documentElement && document.documentElement.lang ? document.documentElement.lang : '').toLowerCase();
    if (docLang.indexOf('zh') !== -1) return 'ZH';
    if (docLang.indexOf('th') !== -1) return 'TH';
    return 'EN';
  }

  function t(key) {
    var d = I18N[state.lang] || I18N.EN || {};
    return d[key] !== undefined ? d[key] : ((I18N.EN && I18N.EN[key]) || key);
  }

  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function syncStatusUI() {
    var isLive = state.adapterMode === 'live';
    var isMock = state.adapterMode === 'mock';
    var isConnected = isLive || isMock;
    document.querySelectorAll('.sr-status-dot').forEach(function (dot) { dot.classList.toggle('is-live', isLive); });
    document.querySelectorAll('.sr-hero-badge').forEach(function (el) {
      el.classList.toggle('is-live', isLive);
      var lbl = el.querySelector('.sr-badge-text');
      if (lbl) lbl.textContent = isLive ? t('statusBadgeLive') : t('statusBadgePending');
    });
    var headerDeskLabel = document.getElementById('headerDeskLabel');
    if (headerDeskLabel) headerDeskLabel.textContent = isConnected ? t('deskBtnLive') : t('deskBtnOffline');
    var bottomText = document.getElementById('bottomBarStatusText');
    if (bottomText) bottomText.textContent = isConnected ? t('bottomBarLive') : t('bottomBarOffline');
    var bottomBtn = document.getElementById('bottomBarDeskBtn');
    if (bottomBtn) bottomBtn.textContent = isConnected ? t('bottomBarBtnLive') : t('bottomBarBtnOffline');
    var footerAdapter = document.getElementById('footerAdapterStatus');
    if (footerAdapter) footerAdapter.textContent = isConnected ? t('footerAdapterLive') : t('footerAdapterOffline');
    var drawerStatus = document.getElementById('drawerStatusText');
    if (drawerStatus) {
      if (isConnected) {
        drawerStatus.textContent = t('drawerStatusLive');
      } else {
        drawerStatus.textContent = t('drawerStatusOffline');
      }
    }
    var isClosed = state.sessionStatus === 'closed';
    var msgIn = document.getElementById('liveMsgInput');
    var sendBtn = document.querySelector('#liveMessageForm button[type="submit"]');
    if (msgIn) {
      msgIn.disabled = isClosed;
      msgIn.readOnly = Boolean(state.isLiveSending && !isClosed);
    }
    if (sendBtn) {
      sendBtn.disabled = isClosed || state.isLiveSending;
      if (typeof sendBtn.setAttribute === 'function') sendBtn.setAttribute('aria-busy', state.isLiveSending ? 'true' : 'false');
    }
    var menuBtn = document.getElementById('drawerMenuBtn');
    var menuEl = document.getElementById('drawerMenu');
    var offlineView = document.getElementById('drawerOfflineView');
    var liveView = document.getElementById('drawerLiveView');
    var liveFooter = document.getElementById('drawerLiveFooter');
    if (offlineView) offlineView.hidden = isConnected;
    if (liveView) {
      liveView.hidden = !isConnected;
      syncDrawerMockNotice(liveView, isMock);
      var claimForm = document.getElementById('liveClaimForm');
      if (claimForm) claimForm.hidden = true;
    }
    if (menuBtn) {
      menuBtn.hidden = !(isConnected && liveView);
      if (menuBtn.hidden && menuEl) {
        menuEl.hidden = true;
        state.drawerMenuOpen = false;
        menuBtn.setAttribute('aria-expanded', 'false');
      }
    }
    if (liveFooter) liveFooter.hidden = !isConnected;
  }

  function renderFallbackLinksHtml(brief) {
    var cfg = window.ANTHAI_CONFIG || {};
    var mail = cfg.directEmail || 'info@an-thai.com';
    var mailHref = 'mailto:' + encodeURIComponent(mail)
      + (brief ? ('?subject=' + encodeURIComponent('[' + (cfg.brandLabel || 'AN-THAI') + '] Technical Inquiry') + '&body=' + encodeURIComponent(brief)) : '');
    var links = [
      '<a href="' + esc(mailHref) + '" class="btn btn-outline" style="padding:5px 10px;font-size:11px;">' + esc(mail) + '</a>'
    ];
    if (!cfg.hideDirectMessengers) {
      var waHref = 'https://wa.me/66902921749' + (brief ? ('?text=' + encodeURIComponent(brief)) : '');
      links.push('<a href="' + esc(waHref) + '" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp" style="padding:5px 10px;font-size:11px;">WhatsApp +66 90 292 1749</a>');
      links.push('<a href="https://line.me/ti/p/p0_XsfILmH" target="_blank" rel="noopener noreferrer nofollow" class="btn btn-line" style="padding:5px 10px;font-size:11px;">LINE</a>');
    }
    return '<div class="contact-channels-row" style="margin-top:8px;">' + links.join('') + '</div>';
  }

  function syncDrawerMockNotice(liveView, isMock) {
    if (!liveView || typeof document.createElement !== 'function') return;
    var existing = liveView.querySelector('[data-sr-mock-banner]');
    if (!isMock) {
      if (existing) existing.hidden = true;
      return;
    }
    if (!existing) {
      existing = document.createElement('div');
      existing.setAttribute('data-sr-mock-banner', '1');
      existing.className = 'mock-notice';
      if (typeof liveView.insertBefore === 'function' && liveView.firstChild) {
        liveView.insertBefore(existing, liveView.firstChild);
      } else if (typeof liveView.appendChild === 'function') {
        liveView.appendChild(existing);
      }
    }
    existing.hidden = false;
    existing.innerHTML = '<div>' + esc(t('mockDrawerNotice')) + '</div>' + renderFallbackLinksHtml('');
  }

  function syncContactSubmitMode() {
    var submitBtn = document.getElementById('contactSubmitBtn');
    if (submitBtn) {
      submitBtn.textContent = state.inquiryApiConfigured ? t('fSubmitApi') : t('fSubmitEmail');
      submitBtn.disabled = Boolean(state.isContactSubmitting);
      if (typeof submitBtn.setAttribute === 'function') submitBtn.setAttribute('aria-busy', state.isContactSubmitting ? 'true' : 'false');
    }
    var statusEl = document.getElementById('contactApiStatus');
    if (statusEl) {
      statusEl.textContent = '';
      statusEl.hidden = true;
    }
  }

  async function probeInquiryBackend() {
    if (!window.ANTHAI_CONFIG.inquiryEndpoint || window.location.protocol === 'file:') return;
    if (!document.getElementById('contactScopeForm')) return;
    try {
      var res = await fetch(window.ANTHAI_CONFIG.inquiryEndpoint, { method: 'GET', headers: { Accept: 'application/json' } });
      if (!res.ok) return;
      var payload = await res.json().catch(function () { return {}; });
      state.inquiryApiConfigured = Boolean(payload && payload.configured === true);
      syncContactSubmitMode();
    } catch (e) {
      state.inquiryApiConfigured = false;
      syncContactSubmitMode();
    }
  }

  // Insights category filter (multi-tag via data-article-units / data-article-unit)
  var legacyFilterBtns = Array.from(document.querySelectorAll('.filter-btn[data-filter]')).filter(function (btn) {
    return !btn.closest('#insightsFilters');
  });
  legacyFilterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var unit = btn.getAttribute('data-filter');
      legacyFilterBtns.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
      document.querySelectorAll('[data-article-units], [data-article-unit]').forEach(function (card) {
        var tags = (card.getAttribute('data-article-units') || card.getAttribute('data-article-unit') || '').split(/\s+/).filter(Boolean);
        card.hidden = !(unit === 'all' || tags.indexOf(unit) !== -1);
      });
    });
  });

  // GA4 link hooks (avoid PII and duplicate tracking)
  document.querySelectorAll('a[href^="mailto:"]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (a.hasAttribute('data-track-handled')) return;
      window.ANTHAI_TRACK('email_click', { channel: 'email', page: window.location ? window.location.pathname : '' });
    });
  });
  document.querySelectorAll('a[href^="tel:"]').forEach(function (a) {
    a.addEventListener('click', function () {
      window.ANTHAI_TRACK('phone_click', { channel: 'phone', page: window.location ? window.location.pathname : '' });
    });
  });
  document.querySelectorAll('a[href*="wa.me"]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (a.hasAttribute('data-track-handled')) return;
      window.ANTHAI_TRACK('whatsapp_click', { channel: 'whatsapp', page: window.location ? window.location.pathname : '' });
    });
  });
  document.querySelectorAll('a[href*="contact.html"], a[href*="line.me"]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (a.hasAttribute('data-track-handled')) return;
      var ch = (a.getAttribute('href') || '').indexOf('line.me') !== -1 ? 'line' : 'contact_page';
      window.ANTHAI_TRACK('contact_click', { channel: ch, page: window.location ? window.location.pathname : '' });
    });
  });

  var PUBLISHED_SLUGS = /*__PUBLISHED_SLUGS_START__*/{"article":[],"update":[],"brochure":[]}/*__PUBLISHED_SLUGS_END__*/;

  function initContentTelemetry() {
    var UTM_AI_ALIASES = {
      'chatgpt.com': 'chatgpt', 'chat.openai.com': 'chatgpt', 'openai.com': 'chatgpt',
      'perplexity.ai': 'perplexity', 'claude.ai': 'claude', 'gemini.google.com': 'gemini',
      'copilot.microsoft.com': 'copilot', 'bing.com': 'bing', 'you.com': 'you'
    };
    try {
      var refRaw = (document.referrer || '').trim();
      var search = new URLSearchParams(window.location ? window.location.search : '');
      var utmSrc = (search.get('utm_source') || '').toLowerCase().trim();
      var aiSource = '';
      if (utmSrc && Object.prototype.hasOwnProperty.call(UTM_AI_ALIASES, utmSrc)) {
        aiSource = UTM_AI_ALIASES[utmSrc];
      } else if (refRaw) {
        var host = '';
        try { host = new URL(refRaw).hostname.toLowerCase().replace(/^www\./, ''); } catch (e) {}
        if (host && Object.prototype.hasOwnProperty.call(UTM_AI_ALIASES, host)) {
          aiSource = UTM_AI_ALIASES[host];
        } else {
          for (var key in UTM_AI_ALIASES) {
            if (Object.prototype.hasOwnProperty.call(UTM_AI_ALIASES, key) && (host === key || host.endsWith('.' + key))) {
              aiSource = UTM_AI_ALIASES[key];
              break;
            }
          }
        }
      }
      var dedupeKey = 'anthai_ai_ref_' + aiSource;
      if (aiSource && (!window.sessionStorage || !window.sessionStorage.getItem(dedupeKey))) {
        window.ANTHAI_TRACK('ai_referral', {
          ai_source: aiSource,
          landing_page: window.location ? window.location.pathname : '/'
        }, function () {
          try { if (window.sessionStorage) window.sessionStorage.setItem(dedupeKey, '1'); } catch (e) {}
        });
      }
    } catch (e) {}

    if (document.querySelectorAll) {
      document.querySelectorAll('[data-track="content_cta_click"]').forEach(function (el) {
        el.setAttribute('data-track-handled', '1');
        el.addEventListener('click', function () {
          var cType = (el.getAttribute('data-track-type') || '').toLowerCase();
          var rawSlug = (el.getAttribute('data-track-slug') || '').toLowerCase();
          var cUnit = (el.getAttribute('data-track-unit') || 'general').toLowerCase();
          var cTarget = (el.getAttribute('data-track-target') || 'contact').toLowerCase();
          var allowed = (PUBLISHED_SLUGS && Array.isArray(PUBLISHED_SLUGS[cType])) ? PUBLISHED_SLUGS[cType] : [];
          var safeSlug = (allowed.indexOf(rawSlug) !== -1) ? rawSlug : '';
          if (['article', 'update', 'brochure'].indexOf(cType) !== -1 && !safeSlug) return;
          window.ANTHAI_TRACK('content_cta_click', {
            content_type: cType || 'page',
            slug: safeSlug,
            unit: cUnit,
            target: cTarget
          });
        });
      });

      var filterBtns = document.querySelectorAll('#insightsFilters .filter-btn[data-filter]');
      if (filterBtns.length) {
        var cards = document.querySelectorAll('.insights-grid .insight-card[data-article-units]');
        var emptyNote = document.getElementById('insightsFilterEmpty');
        var searchBox = document.getElementById('insightsSearch');
        var feedGrid = document.querySelector('[data-sr-feed]');
        var layouts = document.querySelectorAll('[data-sr-feed-layout-choice]');
        if (feedGrid) layouts.forEach(function (button) {
          button.addEventListener('click', function () {
            var mode = button.getAttribute('data-sr-feed-layout-choice');
            if (mode !== 'cards' && mode !== 'list') return;
            feedGrid.setAttribute('data-sr-feed-layout', mode);
            layouts.forEach(function (b) {
              var active = b === button;
              b.classList.toggle('is-active', active);
              b.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
          });
        });
        var selected = 'all';
        var selectedType = 'all';
        var filterPanel = document.getElementById('srFeedFilter');
        var filterSummary = filterPanel && filterPanel.querySelector('summary');
        var filterCount = filterPanel && filterPanel.querySelector('.sr-feed-filter-count');
        var filterDone = document.getElementById('srFeedFilterDone');
        function closeFeedFilter(restoreFocus) {
          if (!filterPanel || !filterPanel.open) return;
          filterPanel.open = false;
          if (restoreFocus && filterSummary) filterSummary.focus();
        }
        if (filterPanel) {
          if (filterDone) filterDone.addEventListener('click', function () { closeFeedFilter(true); });
          filterPanel.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && filterPanel.open) {
              event.preventDefault();
              closeFeedFilter(true);
            }
          });
          document.addEventListener('click', function (event) {
            if (!filterPanel.contains(event.target)) closeFeedFilter(false);
          });
        }

        var typeBtns = document.querySelectorAll('#insightsTypes .filter-btn[data-type-filter]');
        var applyFilter = function () {
          var q = searchBox ? searchBox.value.trim().toLowerCase() : '';
          var shown = 0;
          cards.forEach(function (card) {
            var units = (card.getAttribute('data-article-units') || '').toLowerCase().split(/\s+/);
            var hay = card.getAttribute('data-search') || (card.textContent || '').toLowerCase();
            var type = card.getAttribute('data-type') || 'insight';
            var match = (selected === 'all' || units.indexOf(selected) !== -1)
              && (selectedType === 'all' || type === selectedType)
              && (!q || hay.indexOf(q) !== -1);
            card.hidden = !match;
            if (match) shown += 1;
          });
          if (emptyNote) emptyNote.hidden = shown > 0;
          if (filterCount) {
            var count = Number(selected !== 'all') + Number(selectedType !== 'all');
            filterCount.textContent = String(count);
            filterCount.hidden = count === 0;
          }
        };
        filterBtns.forEach(function (btn) {
          btn.addEventListener('click', function () {
            selected = (btn.getAttribute('data-filter') || 'all').toLowerCase();
            filterBtns.forEach(function (b) {
              var active = b === btn;
              b.classList.toggle('is-active', active);
              b.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
            applyFilter();
          });
        });
        typeBtns.forEach(function (btn) {
          btn.addEventListener('click', function () {
            selectedType = (btn.getAttribute('data-type-filter') || 'all').toLowerCase();
            typeBtns.forEach(function (b) {
              var active = b === btn;
              b.classList.toggle('is-active', active);
              b.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
            applyFilter();
          });
        });
        if (searchBox) {
          searchBox.addEventListener('input', applyFilter);
          var focusSearch = function () { try { searchBox.focus({ preventScroll: true }); } catch (e) {} };
          if (window.location && window.location.hash === '#search') {
            focusSearch();
            if (window.addEventListener) window.addEventListener('load', function () { setTimeout(focusSearch, 60); });
          }
          if (window.addEventListener) window.addEventListener('hashchange', function () { if (window.location.hash === '#search') focusSearch(); });
          document.querySelectorAll('a[href$="#search"]').forEach(function (a) {
            a.addEventListener('click', function () { setTimeout(focusSearch, 0); });
          });
        }
      }
    }
  }
  initContentTelemetry();

  // SourceRating Live Adapter & i18n UI
  var adapter = null;
  var liveMount = document.getElementById('liveMessagesMount');
  var liveFeedback = document.getElementById('liveFeedback');

  function showLiveFeedback(msg, kind) {
    if (!liveFeedback) return;
    liveFeedback.className = 'notice-box ' + (kind === 'ok' ? 'is-ok' : (kind === 'err' ? 'is-err' : 'is-neutral'));
    liveFeedback.textContent = msg;
    liveFeedback.hidden = !msg;
  }

  function formatMessageTime(rawIso) {
    if (!rawIso) return '';
    var d = new Date(rawIso);
    if (isNaN(d.getTime())) return '';
    var pad = function (n) { return n < 10 ? '0' + n : String(n); };
    return pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes());
  }

  function renderLiveMessages(messages) {
    if (!liveMount) return;
    if (!Array.isArray(messages) || messages.length === 0) {
      var emptyKey = (state.isMock || state.adapterMode === 'mock') ? 'liveWelcomeEmptyMock' : 'liveWelcomeEmpty';
      liveMount.innerHTML = '<div class="notice-box is-neutral">' + esc(t(emptyKey)) + '</div>';
      return;
    }
    liveMount.innerHTML = messages.map(function (m) {
      var rawText = String(m.text || m.body || m.content || '');
      var isHandoverNotice = /^visitor requested engineering team handover\.?$/i.test(rawText.trim());
      var role = String(m.senderKind || m.sender || m.senderType || m.senderRole || m.role || 'ai').toLowerCase();
      if (isHandoverNotice) role = 'system';
      var isGuestRole = (role === 'guest' || role === 'visitor' || role === 'user');
      var isHumanRole = (role === 'human' || role === 'staff' || role === 'admin' || role === 'operator' || role === 'member' || role === 'agent_human');
      var cls = isGuestRole ? 'is-guest'
        : (isHumanRole ? 'is-human'
        : (role === 'system' ? 'is-system' : ''));
      var roleLabel = isGuestRole ? ''
        : (isHumanRole ? (m.orgVerified ? t('liveRoleHumanVerified') : t('liveRoleHuman'))
        : (role === 'system' ? t('liveRoleSystem') : t('liveRoleAi')));
      var displayText = isHandoverNotice ? t('liveSystemHandover') : rawText;
      var ts = formatMessageTime(m.createdAt);
      var metaHtml = '';
      if (isGuestRole) {
        if (ts) metaHtml = '<div class="msg-meta msg-time">' + esc(ts) + '</div>';
      } else {
        var meta = esc(roleLabel) + (ts ? ' · ' + esc(ts) : '');
        metaHtml = '<div class="msg-meta">' + meta + '</div>';
      }
      return '<div class="msg-bubble ' + cls + '">' + metaHtml + '<div>' + esc(displayText) + '</div></div>';
    }).join('');
    var body = document.querySelector('.drawer-body');
    if (body) body.scrollTop = body.scrollHeight;
  }

  function sanitizePostUrl(rawUrl) {
    if (!rawUrl || typeof rawUrl !== 'string') return '';
    var trimmed = rawUrl.trim();
    if (trimmed.indexOf('/assets/') === 0 || trimmed.indexOf('https://') === 0 || trimmed.indexOf('http://') === 0) {
      return trimmed;
    }
    return '';
  }

  function renderPublicPosts(posts, isMock) {
    var updatesSec = document.getElementById('fieldUpdatesSection');
    var updatesMount = document.getElementById('fieldUpdatesMount');
    if (!updatesSec || !updatesMount) return;
    var visible = Array.isArray(posts) ? posts.filter(function (p) {
      return p && p.visibility === 'public' && (p.publish_status === 'published' || p.publish_status === 'corrected');
    }) : [];
    state.lastPosts = visible;
    state.postsIsMock = !!isMock;
    if (visible.length === 0) {
      updatesMount.innerHTML = '';
      updatesSec.hidden = true;
      return;
    }
    var banner = updatesSec.querySelector('[data-sr-updates-banner]');
    if (!banner && typeof document.createElement === 'function') {
      banner = document.createElement('div');
      banner.setAttribute('data-sr-updates-banner', '1');
      if (updatesMount.parentNode && typeof updatesMount.parentNode.insertBefore === 'function') {
        updatesMount.parentNode.insertBefore(banner, updatesMount);
      }
    }
    if (banner) {
      banner.className = isMock ? 'mock-notice' : 'mock-notice is-live';
      banner.textContent = isMock ? t('updatesMockNotice') : t('updatesLiveNotice');
    }
    updatesMount.innerHTML = visible.slice(0, 6).map(function (p) {
      var titleText = (state.lang === 'ZH' && p.title_zh) ? p.title_zh
        : ((state.lang === 'TH' && p.title_th) ? p.title_th : (p.title || ''));
      var bodyText = (state.lang === 'ZH' && p.body_markdown_zh) ? p.body_markdown_zh
        : ((state.lang === 'TH' && p.body_markdown_th) ? p.body_markdown_th : (p.body_markdown || p.summary || ''));
      var isTest = Boolean(p.is_test || (p.id && String(p.id).indexOf('TEST-') === 0));
      var cardMock = Boolean(p.isMock || isMock);
      var statusKey = p.publish_status === 'corrected' ? 'publicPostBadgeCorrected' : 'publicPostBadgePublished';
      var statusCls = p.publish_status === 'corrected' ? 'is-corrected' : 'is-published';
      var dateStamp = String(p.corrected_at || p.published_at || p.date || '').slice(0, 10);
      var imgUrl = sanitizePostUrl(p.image_url);
      var extUrl = sanitizePostUrl(p.external_url);
      var badgesHtml = '<div class="post-badges">'
        + (isTest ? '<span class="post-badge is-test">' + esc(t('publicPostBadgeTest')) + '</span>' : '')
        + (cardMock ? '<span class="post-badge is-mock">' + esc(t('publicPostBadgeMock')) + '</span>' : '')
        + ((p.source_kind === 'ai_grounded' || p.ai_used === true) ? '<span class="post-badge is-ai">' + esc(t('publicPostBadgeAiGrounded')) + '</span>' : '')
        + (p.project_ref ? '<span class="post-badge is-project">' + esc(t('publicPostBadgeProjectRef') + String(p.project_ref).slice(0, 48)) + '</span>' : '')
        + '<span class="post-badge ' + statusCls + '">' + esc(t(statusKey)) + (p.publish_status === 'corrected' && p.revision_no ? (' v' + esc(String(p.revision_no))) : '') + '</span>'
        + '</div>';
      var mediaHtml = imgUrl
        ? '<div class="post-card-media"><img src="' + esc(imgUrl) + '" alt="' + esc(titleText) + '" loading="lazy" decoding="async" />'
          + (p.image_caption ? '<div class="post-card-caption">' + esc(p.image_caption) + '</div>' : '')
          + '</div>'
        : '';
      var footerHtml = '<div class="insight-meta" style="margin-top:10px;justify-content:space-between;">'
        + '<span>' + esc(p.provider_name || t('publicPostSourceLabel')) + '</span>'
        + (extUrl ? '<a href="' + esc(extUrl) + '" target="_blank" rel="noopener noreferrer" style="color:var(--accent);font-weight:700;">' + esc(t('publicPostOpenRef')) + '</a>' : '')
        + '</div>';
      return '<article class="insight-card" id="' + esc(p.id || '') + '" data-post-id="' + esc(p.id || '') + '" data-publish-status="' + esc(p.publish_status || '') + '">'
        + '<div>'
        + '<div class="insight-meta" style="justify-content:space-between;">' + badgesHtml + '<span>' + esc(dateStamp) + '</span></div>'
        + '<h3 class="h3" style="margin-top:8px;">' + esc(titleText) + '</h3>'
        + '<p class="muted" style="margin-top:6px;font-size:12.5px;line-height:1.55;">' + esc(bodyText) + '</p>'
        + mediaHtml
        + footerHtml
        + '</div></article>';
    }).join('');
    updatesSec.hidden = false;
  }

  async function refreshPublicPosts() {
    if (!adapter || (state.adapterMode !== 'live' && state.adapterMode !== 'mock')) return;
    if (typeof adapter.listPublicPosts !== 'function') return;
    var res = await adapter.listPublicPosts();
    if (res && res.ok) {
      renderPublicPosts(res.posts || [], Boolean(res.isMock));
    }
  }

  async function initAdapter() {
    if (!aiCustomerServiceEnabled()) return;
    if (typeof window.SourceRatingEmbedAdapter !== 'function') return;
    var srCfg = (window.ANTHAI_CONFIG && window.ANTHAI_CONFIG.sourceRating) || {};
    var srModeParam = '';
    try {
      if (typeof URLSearchParams === 'function') {
        srModeParam = (new URLSearchParams(window.location.search || '')).get('sr_mode') || '';
      }
    } catch (e) {}
    var forceOffline = srModeParam === 'offline' || srCfg.forceOffline === true;
    var host = (window.location && window.location.hostname) ? String(window.location.hostname).toLowerCase().replace(/\.+$/, '') : '';
    var isAllowedMockHost = (
      host === 'localhost' ||
      host === '127.0.0.1' ||
      host === '[::1]' ||
      /\.vercel\.app$/i.test(host) ||
      (window.location && window.location.protocol === 'file:')
    );
    // Allow explicit ?sr_mode=mock strictly on non-production preview/local hosts (arbitrary production domains cannot opt in).
    var mockFallback = (!forceOffline && isAllowedMockHost && srModeParam === 'mock');

    adapter = new window.SourceRatingEmbedAdapter({
      bridgeEndpoint: srCfg.bridgeEndpoint || '/api/sr-bridge',
      apiBaseUrl: srCfg.apiBaseUrl || '',
      workspaceKey: srCfg.workspaceKey || 'an-thai-th',
      callerKind: srCfg.callerKind || 'an_thai_v1_1',
      defaultLang: detectInitialLang().toLowerCase(),
      mockFallback: mockFallback,
      forceOffline: forceOffline,
      onStatusChange: function (info) {
        state.adapterMode = info.mode || 'unconfigured';
        state.isMock = Boolean(info.isMock);
        state.sessionId = info.sessionId || '';
        state.sessionStatus = (adapter && adapter.session && adapter.session.status) || state.sessionStatus || '';
        syncStatusUI();
        if (state.adapterMode === 'live' && state.sessionId) {
          window.ANTHAI_TRACK('chat_session_started', { sessionId: state.sessionId });
        }
      }
    });
    var myUiGen = state.uiGeneration;
    var res = await adapter.init();
    if (myUiGen !== state.uiGeneration || (res && res.obsolete)) return;
    if (res && res.ok && (res.mode === 'live' || res.mode === 'mock')) {
      if (res.session && res.session.status) state.sessionStatus = res.session.status;
      if (res.session && res.session.assignedStaffLabel) state.assignedStaffLabel = String(res.session.assignedStaffLabel);
      if (adapter.session && adapter.session.sessionId && typeof adapter.getSession === 'function') {
        var gs = await adapter.getSession();
        if (myUiGen !== state.uiGeneration || (gs && gs.obsolete)) return;
        if (gs && gs.ok && gs.session) {
          if (gs.session.status) state.sessionStatus = gs.session.status;
          state.assignedStaffLabel = gs.session.assignedStaffLabel ? String(gs.session.assignedStaffLabel) : '';
        } else if (gs && gs.sessionReset) {
          applySessionResetUI();
          await refreshPublicPosts();
          return;
        }
      }
      if (myUiGen !== state.uiGeneration) return;
      syncStatusUI();
      if (state.sessionStatus === 'closed') showLiveFeedback(t('liveClosedNotice'), 'neutral');
      renderLiveMessages(res.messages || []);
      await refreshPublicPosts();
    }
  }

  function applySessionResetUI() {
    state.sessionId = '';
    state.sessionStatus = '';
    state.assignedStaffLabel = '';
    state.requestId = '';
    state.pendingLiveMsg = null;
    state.pendingContactFollowUp = null;
    state.pollGeneration += 1;
    syncStatusUI();
    renderLiveMessages([]);
    showLiveFeedback(t('liveSessionReset'), 'neutral');
  }

  function refreshDrawerTranscript(expectedUiGen, expectedSessionId) {
    if (!adapter || typeof adapter.listMessages !== 'function') return;
    var renderGen = ++state.transcriptRenderGen;
    adapter.listMessages().then(function (listRes) {
      if (!listRes || listRes.obsolete || listRes.staleSessionIgnored) return;
      if (expectedUiGen !== state.uiGeneration || renderGen !== state.transcriptRenderGen) return;
      var curSid = adapter && adapter.session ? adapter.session.sessionId : '';
      if (expectedSessionId && curSid && curSid !== expectedSessionId) return;
      if (listRes.sessionReset) { applySessionResetUI(); return; }
      if (listRes.ok) renderLiveMessages(listRes.messages);
    }).catch(function () {});
  }

  function setDrawerMenuOpen(open) {
    var menuBtn = document.getElementById('drawerMenuBtn');
    var menuEl = document.getElementById('drawerMenu');
    state.drawerMenuOpen = Boolean(open && menuBtn && menuEl && !menuBtn.hidden);
    if (menuEl) menuEl.hidden = !state.drawerMenuOpen;
    if (menuBtn) menuBtn.setAttribute('aria-expanded', state.drawerMenuOpen ? 'true' : 'false');
  }

  var drawerMenuBtn = document.getElementById('drawerMenuBtn');
  if (drawerMenuBtn) {
    drawerMenuBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      setDrawerMenuOpen(!state.drawerMenuOpen);
    });
  }

  var liveForm = document.getElementById('liveMessageForm');
  var liveInput = document.getElementById('liveMsgInput');
  if (liveForm && liveInput) {
    liveForm.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (state.isLiveSending) return;
      var text = liveInput.value.trim();
      var connected = state.adapterMode === 'live' || state.adapterMode === 'mock';
      if (!text || !adapter || !connected) return;
      if (state.sessionStatus === 'closed') { showLiveFeedback(t('liveClosedNotice'), 'neutral'); return; }
      var myUiGen = state.uiGeneration;
      var curSessionKey = (adapter.session && adapter.session.sessionId) || 'new';
      if (!state.pendingLiveMsg || state.pendingLiveMsg.text !== text || state.pendingLiveMsg.sessionKey !== curSessionKey) {
        state.pendingLiveMsg = { text: text, sessionKey: curSessionKey, clientMsgId: makeClientUuid() };
      }
      state.isLiveSending = true;
      syncStatusUI();
      showLiveFeedback('', '');
      var res = null;
      try {
        res = await adapter.sendMessage({
          text: text,
          clientMsgId: state.pendingLiveMsg.clientMsgId,
          context: { page: window.location.pathname, lang: state.lang }
        });
      } finally {
        state.isLiveSending = false;
        syncStatusUI();
      }
      if (myUiGen !== state.uiGeneration || (res && res.obsolete)) return;
      if (!res || !res.ok) {
        if (res && res.sessionReset) {
          state.pendingLiveMsg = null;
          applySessionResetUI();
          return;
        }
        showLiveFeedback(t('liveErrSend') + (res && res.error ? ' (' + res.error + ')' : ''), 'err');
        return;
      }
      state.pendingLiveMsg = null;
      liveInput.value = '';
      if (adapter.session && adapter.session.sessionId) state.sessionId = adapter.session.sessionId;
      if (res.sessionId) state.sessionId = res.sessionId;
      if (res.sessionStatus) state.sessionStatus = res.sessionStatus;
      syncStatusUI();
      if (res.sessionReset) showLiveFeedback(t('liveSessionReset'), 'neutral');
      refreshDrawerTranscript(myUiGen, state.sessionId);
    });
  }

  var liveClearBtn = document.getElementById('liveClearBtn');
  if (liveClearBtn) {
    liveClearBtn.addEventListener('click', async function () {
      setDrawerMenuOpen(false);
      state.uiGeneration += 1;
      state.pollGeneration += 1;
      stopPolling();
      state.isLiveSending = false;
      state.isContactSubmitting = false;
      if (!adapter) return;
      adapter.clearSession();
      state.sessionId = '';
      state.sessionStatus = '';
      state.assignedStaffLabel = '';
      state.requestId = '';
      state.pendingLiveMsg = null;
      state.pendingContactFollowUp = null;
      showLiveFeedback('', '');
      syncStatusUI();
      renderLiveMessages([]);
      if (state.adapterMode !== 'live' && state.adapterMode !== 'mock') {
        await initAdapter();
      } else {
        startPolling();
      }
    });
  }

  var liveClaimForm = document.getElementById('liveClaimForm');
  if (liveClaimForm) {
    liveClaimForm.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (!adapter || typeof adapter.claimAccount !== 'function') {
        showLiveFeedback(t('liveClaimNotSupported'), 'neutral');
        return;
      }
      var emailEl = document.getElementById('liveClaimEmail');
      var email = emailEl ? emailEl.value.trim() : '';
      if (!email || state.adapterMode !== 'live') return;
      var res = await adapter.claimAccount(email);
      if (res.ok) {
        showLiveFeedback(t('liveOkClaim') + email, 'ok');
        if (emailEl) emailEl.value = '';
      } else {
        showLiveFeedback(t('liveErrClaim') + (res.error ? ' (' + res.error + ')' : ''), 'err');
      }
    });
  }

  // Drawer Accessibility + Focus Trap
  var drawer = document.getElementById('deskDrawer');
  var drawerClose = document.getElementById('drawerCloseBtn');
  var mainEl = document.getElementById('main-content');

  function getFocusable(container) {
    return Array.prototype.slice.call(
      container.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])')
    ).filter(function (el) { return el.offsetParent !== null; });
  }

  function startPolling() {
    stopPolling();
    if (state.adapterMode !== 'live') return;
    var myUiGen = state.uiGeneration;
    var pollGen = ++state.pollGeneration;
    function scheduleNext() {
      if (myUiGen !== state.uiGeneration || pollGen !== state.pollGeneration) return;
      if (!drawer || !drawer.classList.contains('is-open')) return;
      state.pollTimer = window.setTimeout(async function () {
        if (myUiGen !== state.uiGeneration || pollGen !== state.pollGeneration) return;
        if (!adapter || state.adapterMode !== 'live' || !drawer || !drawer.classList.contains('is-open')) return;
        if (typeof adapter._syncFromStorage === 'function') adapter._syncFromStorage();
        if (!adapter.session || !adapter.session.sessionId) {
          scheduleNext();
          return;
        }
        if (state.isPollingInFlight) {
          scheduleNext();
          return;
        }
        state.isPollingInFlight = true;
        var expectedSid = adapter.session.sessionId;
        var renderGen = ++state.transcriptRenderGen;
        try {
          var r = await adapter.listMessages();
          if (!r || r.obsolete || r.staleSessionIgnored) return;
          if (myUiGen !== state.uiGeneration || pollGen !== state.pollGeneration) return;
          if (!drawer || !drawer.classList.contains('is-open')) return;
          if (!adapter || !adapter.session || adapter.session.sessionId !== expectedSid) {
            if (r.sessionReset) applySessionResetUI();
            return;
          }
          if (r.sessionReset) { applySessionResetUI(); return; }
          if (r.ok && renderGen === state.transcriptRenderGen) {
            var prevStatus = state.sessionStatus;
            if (r.status) state.sessionStatus = r.status;
            if (r.status && (r.status === 'human_active' || r.status !== prevStatus) && typeof adapter.getSession === 'function') {
              var sRes = await adapter.getSession();
              if (!sRes || sRes.obsolete || sRes.staleSessionIgnored) return;
              if (myUiGen !== state.uiGeneration || pollGen !== state.pollGeneration) return;
              if (!drawer || !drawer.classList.contains('is-open')) return;
              if (sRes.sessionReset) { applySessionResetUI(); return; }
              if (!adapter || !adapter.session || adapter.session.sessionId !== expectedSid) return;
              if (sRes.ok && sRes.session) {
                if (sRes.session.status) state.sessionStatus = sRes.session.status;
                state.assignedStaffLabel = sRes.session.assignedStaffLabel ? String(sRes.session.assignedStaffLabel) : '';
              }
            }
            if (state.sessionStatus !== 'human_active') state.assignedStaffLabel = '';
            syncStatusUI();
            if (state.sessionStatus === 'closed') showLiveFeedback(t('liveClosedNotice'), 'neutral');
            if (renderGen === state.transcriptRenderGen) renderLiveMessages(r.messages);
          }
        } finally {
          state.isPollingInFlight = false;
          scheduleNext();
        }
      }, 3000);
    }
    scheduleNext();
  }
  function stopPolling() {
    state.pollGeneration += 1;
    if (state.pollTimer) { window.clearTimeout(state.pollTimer); state.pollTimer = null; }
  }

  function normalizeRoute(val) {
    if (!val) return '';
    var s = String(val).toLowerCase();
    // Match explicit unit codes first so keywords like "Equipment" in "03 Powder-Process Equipment"
    // or "Testing" in "04 Field Testing Instruments" never cross-route.
    if (/\b01\b/.test(s)) return '01 Testing & Engineering Services';
    if (/\b02\b/.test(s)) return '02 Steel Structures & Procurement';
    if (/\b03\b/.test(s)) return '03 Cement & Mining Engineering';
    if (/\b04\b/.test(s)) return '04 Testing & Measurement Equipment';
    if (s.indexOf('cement') !== -1 || s.indexOf('mining') !== -1 || s.indexOf('crush') !== -1 || s.indexOf('kiln') !== -1 || s.indexOf('pyro') !== -1 || s.indexOf('powder') !== -1 || s.indexOf('grind') !== -1 || s.indexOf('mill') !== -1) {
      return '03 Cement & Mining Engineering';
    }
    if (s.indexOf('instr') !== -1 || s.indexOf('equip') !== -1 || s.indexOf('sensor') !== -1) {
      return '04 Testing & Measurement Equipment';
    }
    if (s.indexOf('steel') !== -1 || s.indexOf('procurement') !== -1) {
      return '02 Steel Structures & Procurement';
    }
    if (s.indexOf('data-center') !== -1 || s.indexOf('datacenter') !== -1 || s.indexOf('data center') !== -1) {
      return 'Data Center Infrastructure';
    }
    if (s.indexOf('testing') !== -1 || s.indexOf('geotech') !== -1 || s.indexOf('pile') !== -1 || s.indexOf('engineering') !== -1 || s.indexOf('consult') !== -1 || s.indexOf('precast') !== -1) {
      return '01 Testing & Engineering Services';
    }
    return '';
  }

  var CATEGORY_MAP = {
    pile: 'Pile Integrity Testing Instruments',
    dynamic: 'High-Strain / Dynamic Pile Testing Systems',
    ultrasonic: 'CSL / Ultrasonic Testing Systems',
    static: 'Static Load Test Instrumentation',
    field: 'Geotechnical & Field Testing Equipment',
    lab: 'Material / Laboratory Testing Equipment',
    measurement: 'Load Cells / Sensors / DAQ',
    support: 'Setup / Training / Technical Support'
  };

  function applyQueryContextPrefill(targetRoute, categoryParam, refParam) {
    var matched = normalizeRoute(targetRoute);
    if (matched) {
      var dSel = document.getElementById ? document.getElementById('drawerRoute') : null;
      if (dSel) dSel.value = matched;
      var cSel = document.getElementById ? document.getElementById('cRoute') : null;
      if (cSel) cSel.value = matched;
    }
    var notesLines = [];
    var catKey = categoryParam ? String(categoryParam).toLowerCase() : '';
    if (catKey && Object.prototype.hasOwnProperty.call(CATEGORY_MAP, catKey)) {
      notesLines.push('Equipment Category: ' + CATEGORY_MAP[catKey]);
    } else if (categoryParam) {
      notesLines.push('Category: ' + String(categoryParam));
    }
    if (refParam) {
      if (String(refParam).toLowerCase() === 'data-center' || String(targetRoute || '').toLowerCase() === 'data-center') {
        notesLines.push('Vertical: Data Center Infrastructure (Geotechnical / Structural Steel / Thai PE / Monitoring)');
      } else {
        notesLines.push('Reference ID: ' + String(refParam));
      }
    } else if (targetRoute && String(targetRoute).toLowerCase() === 'data-center') {
      notesLines.push('Vertical: Data Center Infrastructure (Geotechnical / Structural Steel / Thai PE / Monitoring)');
    }
    if (notesLines.length) {
      var prefillText = notesLines.join('\n') + '\nRequirements: ';
      var cNotes = document.getElementById ? document.getElementById('cNotes') : null;
      if (cNotes && !cNotes.value.trim()) cNotes.value = prefillText;
      var dNotes = document.getElementById ? document.getElementById('drawerNotes') : null;
      if (dNotes && !dNotes.value.trim()) dNotes.value = prefillText;
    }
  }

  function openDrawer(prefillRoute) {
    if (!aiCustomerServiceEnabled()) return;
    if (!drawer) return;
    state.lastFocused = document.activeElement;
    drawer.classList.add('is-open');
    drawer.setAttribute('aria-hidden', 'false');
    if (mainEl) mainEl.setAttribute('aria-hidden', 'true');
    if (prefillRoute) {
      var matched = normalizeRoute(prefillRoute);
      var sel = document.getElementById ? document.getElementById('drawerRoute') : null;
      if (sel) {
        if (matched) sel.value = matched;
        else if (sel.options) {
          for (var i = 0; i < sel.options.length; i++) {
            if (sel.options[i].value === prefillRoute) {
              sel.value = prefillRoute;
              break;
            }
          }
        }
      }
    }
    if (adapter && typeof adapter._syncFromStorage === 'function') {
      var prevOpenSid = state.sessionId;
      adapter._syncFromStorage();
      state.sessionId = adapter.session ? adapter.session.sessionId : '';
      state.sessionStatus = adapter.session ? (adapter.session.status || '') : '';
      if (state.sessionId && state.sessionId !== prevOpenSid) {
        refreshDrawerTranscript(state.uiGeneration, state.sessionId);
      }
    }
    syncStatusUI();
    startPolling();
    if (drawerClose) drawerClose.focus();
  }

  function closeDrawer() {
    if (!drawer || !drawer.classList.contains('is-open')) return;
    setDrawerMenuOpen(false);
    stopPolling();
    drawer.classList.remove('is-open');
    drawer.setAttribute('aria-hidden', 'true');
    if (mainEl) mainEl.removeAttribute('aria-hidden');
    if (state.lastFocused && typeof state.lastFocused.focus === 'function') state.lastFocused.focus();
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      if (state.drawerMenuOpen) { setDrawerMenuOpen(false); return; }
      closeDrawer();
      return;
    }
    if (e.key === 'Tab' && drawer && drawer.classList.contains('is-open')) {
      var f = getFocusable(drawer);
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });

  document.querySelectorAll('[data-open-desk]').forEach(function (btn) {
    btn.addEventListener('click', function () { openDrawer(btn.getAttribute('data-open-desk') || ''); });
  });
  if (drawerClose) drawerClose.addEventListener('click', closeDrawer);
  if (drawer) drawer.addEventListener('click', function (e) {
    if (state.drawerMenuOpen && e.target && (!e.target.closest || (!e.target.closest('#drawerMenu') && !e.target.closest('#drawerMenuBtn')))) {
      setDrawerMenuOpen(false);
    }
    if (e.target === drawer) closeDrawer();
  });

  var menuBtn = document.querySelector ? (document.querySelector('.menu-btn') || document.querySelector('.menu-toggle') || document.querySelector('#mobileMenuBtn')) : null;
  var navLinks = document.querySelector ? (document.querySelector('.nav-links') || document.querySelector('.nav-menu') || document.querySelector('#mobileNav')) : null;
  function setMenu(open) {
    if (navLinks && navLinks.classList) {
      if (navLinks.classList.toggle) {
        navLinks.classList.toggle('open', open);
        navLinks.classList.toggle('is-open', open);
      }
    }
    if (menuBtn && menuBtn.setAttribute) {
      menuBtn.setAttribute('aria-expanded', String(open));
      menuBtn.setAttribute('aria-label', open ? (menuBtn.getAttribute('data-close-label') || 'Close menu') : (menuBtn.getAttribute('data-open-label') || 'Open menu'));
    }
    if (open && navLinks && navLinks.querySelector) {
      var firstA = navLinks.querySelector('a');
      if (firstA && firstA.focus) firstA.focus();
    }
  }
  if (menuBtn && menuBtn.addEventListener) {
    menuBtn.addEventListener('click', function () {
      setMenu(menuBtn.getAttribute('aria-expanded') !== 'true');
    });
  }
  if (navLinks && navLinks.querySelectorAll) {
    navLinks.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () { setMenu(false); });
    });
  }
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && menuBtn && menuBtn.getAttribute && menuBtn.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      if (menuBtn.focus) menuBtn.focus();
    }
  });
  document.addEventListener('click', function (event) {
    if (event.target && event.target.closest && !event.target.closest('.site-header')) setMenu(false);
  });
  var langSwitchEl = document.querySelector ? document.querySelector('.header-controls .lang-switch, #mobileLangMount .lang-switch') : null;
  var headerControlsEl = document.querySelector ? document.querySelector('.header-controls') : null;
  var mobileLangMountEl = document.getElementById ? document.getElementById('mobileLangMount') : null;
  function syncResponsiveLangPlacement() {
    if (!langSwitchEl || !headerControlsEl || !mobileLangMountEl) return;
    var isMobile = window.matchMedia ? window.matchMedia('(max-width: 1023px)').matches : false;
    if (isMobile) {
      if (langSwitchEl.parentNode !== mobileLangMountEl) mobileLangMountEl.appendChild(langSwitchEl);
    } else if (langSwitchEl.parentNode !== headerControlsEl) {
      headerControlsEl.insertBefore(langSwitchEl, headerControlsEl.firstChild);
    }
  }
  syncResponsiveLangPlacement();
  if (window.matchMedia) {
    var mql = window.matchMedia('(min-width: 1024px)');
    if (mql && mql.addEventListener) mql.addEventListener('change', function () {
      setMenu(false);
      syncResponsiveLangPlacement();
    });
  }

  // Codex P2 #2 Fix: Preserve nested routes (/cases/, /cases/<slug>.html, /insights/, etc.) across EN/ZH/TH
  function resolveLocalizedPath(pathname, targetLang) {
    var p = pathname || '/';
    var clean = p.replace(/^\/(zh|th)(?=\/|$)/, '') || '/';
    if (clean === '/') clean = '/index.html';
    else if (clean.endsWith('/')) clean = clean + 'index.html';

    // Individual English technical articles stay at /insights/<slug>.html (canonical EN)
    if (clean.indexOf('/insights/') === 0 && clean !== '/insights/index.html') {
      if (targetLang === 'ZH') return '/zh/insights/index.html';
      if (targetLang === 'TH') return '/th/insights/index.html';
      return clean;
    }

    if (targetLang === 'ZH') return '/zh' + (clean.charAt(0) === '/' ? clean : '/' + clean);
    if (targetLang === 'TH') return '/th' + (clean.charAt(0) === '/' ? clean : '/' + clean);
    return clean;
  }

  if (document.querySelectorAll) {
    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        var targetLang = (btn.getAttribute('data-lang') || btn.getAttribute('data-language') || '').toUpperCase();
        if (!targetLang) return;
        try { window.sessionStorage.setItem('anthai_lang', targetLang); } catch (err) {}

        var href = btn.getAttribute('href');
        if (href && href !== '#' && !href.startsWith('javascript:')) {
          var targetUrl = new URL(href, window.location.origin);
          targetUrl.search = window.location.search;
          targetUrl.hash = window.location.hash;
          window.location.href = targetUrl.href;
          e.preventDefault();
          return;
        }

        var newPath = resolveLocalizedPath(window.location.pathname, targetLang);
        window.location.href = newPath + window.location.search + window.location.hash;
        e.preventDefault();
      });
    });
  }

  // Brief & Contact Form (Unified website_url honeypot)
  function buildBrief(f) {
    var brand = (window.ANTHAI_CONFIG && window.ANTHAI_CONFIG.brandLabel) || 'AN-THAI Engineering';
    return [
      brand + ' — Technical Inquiry',
      'Unit: ' + (f.route || 'Not specified'),
      'Location: ' + (f.location || 'Not specified'),
      'Scale: ' + (f.scale || 'Not specified'),
      'Contact: ' + (f.contact || 'Not specified'),
      'Requirements: ' + (f.notes || 'Not specified'),
      'URL: ' + window.location.href
    ].join('\n');
  }
  function openMailto(route, brief) {
    var cfg = window.ANTHAI_CONFIG || {};
    var brand = cfg.brandLabel || 'AN-THAI';
    window.ANTHAI_TRACK('email_click', { source: 'structured_brief', route: route });
    window.location.href = 'mailto:' + encodeURIComponent(cfg.directEmail || 'info@an-thai.com')
      + '?subject=' + encodeURIComponent('[' + brand + '] ' + (route || 'Technical Inquiry'))
      + '&body=' + encodeURIComponent(brief);
  }
  function localizedContactQrHref() {
    var lang = String(state.lang || 'EN').toUpperCase();
    var prefix = lang === 'ZH' ? '/zh' : (lang === 'TH' ? '/th' : '');
    return prefix + '/contact.html#direct-qr';
  }
  function showInquiryFeedback(el, route, brief) {
    if (!el) return;
    openMailto(route, brief);
    el.className = 'notice-box is-neutral';
    var cfg = window.ANTHAI_CONFIG || {};
    var extra = cfg.hideDirectMessengers ? '' : ('<a href="' + esc(localizedContactQrHref()) + '" class="btn btn-outline" style="padding:5px 10px;font-size:11px;">' + esc(t('wechatLabel')) + ' QR</a>');
    el.innerHTML = [
      '<div style="font-weight:700;margin-bottom:6px;">' + esc(t('mailtoOpenedMsg')) + '</div>',
      '<div style="font-size:12px;margin-bottom:8px;line-height:1.4;">' + esc(t('mailtoFallbackHelp')) + '</div>',
      '<div class="contact-channels-row">',
        '<button type="button" class="btn btn-outline" style="padding:5px 10px;font-size:11px;" data-inquiry-copy="">' + esc(t('copyBriefBtn')) + '</button>',
        extra,
        '<span data-copy-status="" hidden style="font-size:11px;font-weight:700;padding:4px 8px;border:1px solid currentColor;"></span>',
      '</div>',
      renderFallbackLinksHtml(brief)
    ].join('');
    el.hidden = false;
    var cpBtn = el.querySelector('[data-inquiry-copy]');
    if (cpBtn) {
      cpBtn.addEventListener('click', function () { copyBrief(brief, el); });
    }
  }
  function showDeliveryFailedFeedback(el, brief) {
    if (!el) return;
    el.className = 'notice-box is-err';
    var cfg = window.ANTHAI_CONFIG || {};
    var extra = cfg.hideDirectMessengers ? '' : ('<a href="' + esc(localizedContactQrHref()) + '" class="btn btn-outline" style="padding:5px 10px;font-size:11px;">' + esc(t('wechatLabel')) + ' QR</a>');
    el.innerHTML = [
      '<div style="font-weight:700;margin-bottom:6px;">' + esc(t('inquiryNotDeliveredTitle')) + '</div>',
      '<div style="font-size:12px;margin-bottom:8px;line-height:1.4;">' + esc(t('inquiryNotDeliveredBody')) + '</div>',
      '<div class="contact-channels-row">',
        '<button type="button" class="btn btn-outline" style="padding:5px 10px;font-size:11px;" data-inquiry-copy="">' + esc(t('copyBriefBtn')) + '</button>',
        extra,
        '<span data-copy-status="" hidden style="font-size:11px;font-weight:700;padding:4px 8px;border:1px solid currentColor;"></span>',
      '</div>',
      renderFallbackLinksHtml(brief)
    ].join('');
    el.hidden = false;
    var cpBtn = el.querySelector('[data-inquiry-copy]');
    if (cpBtn) {
      cpBtn.addEventListener('click', function () { copyBrief(brief, el); });
    }
  }
  async function copyBrief(text, el) {
    var statusBadge = el && typeof el.querySelector === 'function' ? el.querySelector('[data-copy-status]') : null;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) await navigator.clipboard.writeText(text);
      else {
        var ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
      }
      window.ANTHAI_TRACK('brief_copied', {});
      if (statusBadge) { statusBadge.textContent = t('copiedMsg'); statusBadge.hidden = false; }
      else if (el) { el.className = 'notice-box is-ok'; el.textContent = t('copiedMsg'); el.hidden = false; }
    } catch (e) {
      if (statusBadge) { statusBadge.textContent = window.ANTHAI_CONFIG.directEmail; statusBadge.hidden = false; }
      else if (el) { el.className = 'notice-box'; el.textContent = window.ANTHAI_CONFIG.directEmail; el.hidden = false; }
    }
  }

  var dEmailBtn = document.getElementById('drawerEmailBtn');
  var dCopyBtn = document.getElementById('drawerCopyBtn');
  var dFeedback = document.getElementById('drawerFeedback');
  function readDrawer() {
    return {
      route: (document.getElementById('drawerRoute') || {}).value || '',
      location: ((document.getElementById('drawerLoc') || {}).value || '').trim(),
      contact: ((document.getElementById('drawerContact') || {}).value || '').trim(),
      notes: ((document.getElementById('drawerNotes') || {}).value || '').trim()
    };
  }
  if (dEmailBtn) {
    dEmailBtn.addEventListener('click', function () {
      var f = readDrawer();
      if (!f.contact || !f.notes) {
        if (dFeedback) { dFeedback.className = 'notice-box is-err'; dFeedback.textContent = t('validationMsg'); dFeedback.hidden = false; }
        return;
      }
      showInquiryFeedback(dFeedback, f.route, buildBrief(f));
    });
  }
  if (dCopyBtn) dCopyBtn.addEventListener('click', function () { copyBrief(buildBrief(readDrawer()), dFeedback); });

  var contactForm = document.getElementById('contactScopeForm');
  var contactFeedback = document.getElementById('contactFeedback');
  var contactCopyBtn = document.getElementById('contactCopyBtn');
  function readContact() {
    return {
      route: (document.getElementById('cRoute') || {}).value || '',
      location: ((document.getElementById('cLoc') || {}).value || '').trim(),
      scale: ((document.getElementById('cScale') || {}).value || '').trim(),
      contact: ((document.getElementById('cContact') || {}).value || '').trim(),
      notes: ((document.getElementById('cNotes') || {}).value || '').trim(),
      website_url: ((document.getElementById('cWebsiteHp') || {}).value || '').trim()
    };
  }
  if (contactCopyBtn) contactCopyBtn.addEventListener('click', function () { copyBrief(buildBrief(readContact()), contactFeedback); });
  if (contactForm) {
    contactForm.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (state.isContactSubmitting) return;
      var f = readContact();
      if (!f.contact || !f.notes) {
        if (contactFeedback) { contactFeedback.className = 'notice-box is-err'; contactFeedback.textContent = t('validationMsg'); contactFeedback.hidden = false; }
        return;
      }
      if (f.website_url) return;
      var brief = buildBrief(f);
      var myUiGen = state.uiGeneration;
      if (!state.pendingContactFollowUp || state.pendingContactFollowUp.brief !== brief) {
        state.pendingContactFollowUp = { brief: brief, clientMsgId: makeClientUuid() };
      }
      state.isContactSubmitting = true;
      syncContactSubmitMode();
      try {
        if (aiCustomerServiceEnabled() && adapter && (state.adapterMode === 'live' || state.adapterMode === 'mock')) {
          try {
            var srRes;
            if (typeof adapter.submitStructuredInquiry === 'function') {
              srRes = await adapter.submitStructuredInquiry({
                message: brief,
                roomLabel: f.route,
                website_url: f.website_url,
                channelSlug: 'contact-scope-form',
                clientMsgId: state.pendingContactFollowUp.clientMsgId
              });
            } else {
              srRes = await adapter.createSession({
                message: brief,
                roomLabel: f.route,
                website_url: f.website_url,
                channelSlug: 'contact-scope-form'
              });
            }
            if (myUiGen !== state.uiGeneration || (srRes && srRes.obsolete)) return;
            if (srRes && srRes.status === 'filtered') return;
            if (srRes && srRes.ok && srRes.sessionId) {
              state.pendingContactFollowUp = null;
              state.sessionId = srRes.sessionId;
              state.sessionStatus = srRes.status || srRes.sessionStatus || 'ai_active';
              state.requestId = srRes.requestId || state.requestId || '';
              state.assignedStaffLabel = srRes.assignedStaffLabel || '';
              syncStatusUI();
              if (contactFeedback) {
                if (srRes.isMock || !srRes.persistedToSr) {
                  contactFeedback.className = 'notice-box mock-notice';
                  contactFeedback.innerHTML = '<div style="font-weight:700;margin-bottom:6px;">' + esc(t('mockContactNotice')) + ' [' + esc(srRes.requestId || 'MOCK') + ']</div>'
                    + renderFallbackLinksHtml(brief);
                } else {
                  contactFeedback.className = 'notice-box is-ok';
                  contactFeedback.textContent = t('liveContactSent') + (srRes.requestId || srRes.sessionId);
                }
                contactFeedback.hidden = false;
              }
              window.ANTHAI_TRACK('sr_bridge_session_created', { route: f.route, isMock: !!srRes.isMock, requestId: srRes.requestId || '' });
              openDrawer(document.getElementById('contactSubmitBtn') || null);
              refreshDrawerTranscript(myUiGen, state.sessionId);
              // Optional non-blocking Resend notification only after persisted live SR session (when configured on server)
              if (srRes.persistedToSr && !srRes.isMock && state.inquiryApiConfigured && window.ANTHAI_CONFIG.inquiryEndpoint) {
                try {
                  fetch(window.ANTHAI_CONFIG.inquiryEndpoint, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
                    body: JSON.stringify({
                      route: f.route, location: f.location, scale: f.scale,
                      contact: f.contact, notes: f.notes, website_url: f.website_url,
                      lang: state.lang, sourceUrl: window.location.href,
                      mode: 'sr_notification', srRequestId: srRes.requestId || '', srSessionId: srRes.sessionId
                    })
                  }).catch(function () {});
                } catch (notifyErr) {}
              }
              return;
            }
          } catch (srErr) {
            // Automatically fail over to independent Resend backup endpoint below
          }
        }
        if (myUiGen !== state.uiGeneration) return;
        if (window.ANTHAI_CONFIG.inquiryEndpoint) {
          var bCtrl = typeof AbortController === 'function' ? new AbortController() : null;
          var bTimer = bCtrl ? setTimeout(function () { bCtrl.abort(); }, 10000) : null;
          try {
            var res = await fetch(window.ANTHAI_CONFIG.inquiryEndpoint, Object.assign({
              method: 'POST',
              headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
              body: JSON.stringify({
                route: f.route, location: f.location, scale: f.scale,
                contact: f.contact, notes: f.notes, website_url: f.website_url,
                lang: state.lang, sourceUrl: window.location.href, mode: 'email'
              })
            }, bCtrl ? { signal: bCtrl.signal } : {}));
            if (res.ok) {
              var payload = await res.json().catch(function () { return {}; });
              if (payload && payload.ok === true && payload.delivered === true && payload.requestId) {
                var receiptId = String(payload.requestId);
                state.pendingContactFollowUp = null;
                window.ANTHAI_TRACK('rfq_submit_success', { route: f.route, receiptId: receiptId, backend: payload.backend || 'resend' });
                if (contactFeedback) { contactFeedback.className = 'notice-box is-ok'; contactFeedback.textContent = t('backupResendOk') + receiptId; contactFeedback.hidden = false; }
                contactForm.reset();
                return;
              }
            }
          } catch (err) {
            // Both SR and Resend failed/timed out -> explicit NOT DELIVERED guidance below
          } finally {
            if (bTimer) clearTimeout(bTimer);
          }
        }
        if (myUiGen !== state.uiGeneration) return;
        showDeliveryFailedFeedback(contactFeedback, brief);
      } finally {
        state.isContactSubmitting = false;
        syncContactSubmitMode();
      }
    });
  }

  var initialLang = detectInitialLang();
  state.lang = initialLang;
  if (document.querySelectorAll) {
    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      var bLang = (btn.getAttribute('data-lang') || btn.getAttribute('data-language') || '').toUpperCase();
      var isCur = (bLang === initialLang);
      btn.setAttribute('aria-pressed', isCur ? 'true' : 'false');
      if (isCur) btn.setAttribute('aria-current', 'true');
      else btn.removeAttribute('aria-current');
    });
  }
  syncStatusUI();
  syncContactSubmitMode();
  probeInquiryBackend();

  try {
    var globalUrlParams = new URLSearchParams(window.location.search);
    var targetRouteParam = globalUrlParams.get('route') || globalUrlParams.get('unit') || globalUrlParams.get('type') || globalUrlParams.get('service');
    var targetCatParam = globalUrlParams.get('category');
    var targetRefParam = globalUrlParams.get('ref');
    if (targetRouteParam || targetCatParam || targetRefParam) {
      applyQueryContextPrefill(targetRouteParam, targetCatParam, targetRefParam);
    }
  } catch (e) {}

  // Baseline data-quote-form compatibility handler (unified destination info@an-thai.com)
  var quoteForm = document.querySelector ? document.querySelector('[data-quote-form]') : null;
  if (quoteForm) {
    var qLang = (document.documentElement && document.documentElement.lang) || 'en';
    var qCopy = qLang.startsWith('zh') ? {
      category:'设备类别', requirements:'需求', enquiry:'安泰询价', labels:['姓名','公司','邮箱','联系方式','需求类型'],
      status:'询盘内容已准备好，请在邮件应用中发送至 info@an-thai.com。如未打开邮件应用，请联系 info@an-thai.com、WhatsApp (+66 90 292 1749)、LINE (https://line.me/ti/p/p0_XsfILmH) 或微信（James2021）。本网站不会提交表单，也不会创建客户记录。',
      categories:['桩身完整性检测仪器','高应变／动力桩基检测系统','声波透射／超声检测系统','静载试验测量仪器','岩土与现场检测设备','材料／实验室检测设备','荷载传感器／传感器／数据采集系统','安装／培训／技术支持']
    } : qLang === 'th' ? {
      category:'หมวดหมู่เครื่องมือ', requirements:'ข้อกำหนด', enquiry:'สอบถาม AN-THAI', labels:['ชื่อ','บริษัท','อีเมล','ช่องทางติดต่อ','ประเภทคำสอบถาม'],
      status:'เตรียมคำสอบถามแล้ว โปรดส่งจากแอปอีเมลไปยัง info@an-thai.com หากแอปไม่เปิด ให้ติดต่อ info@an-thai.com, WhatsApp (+66 90 292 1749) หรือ LINE (https://line.me/ti/p/p0_XsfILmH) เว็บไซต์นี้ไม่ส่งแบบฟอร์มหรือสร้างข้อมูลลูกค้า',
      categories:['เครื่องมือทดสอบความสมบูรณ์ของเสาเข็ม','ระบบทดสอบเสาเข็มแบบพลศาสตร์ความเครียดสูง','ระบบทดสอบคลื่นเสียงผ่านท่อ / อัลตราโซนิก','เครื่องมือวัดสำหรับการทดสอบรับน้ำหนักแบบสถิต','เครื่องมือทดสอบปฐพีและภาคสนาม','เครื่องมือทดสอบวัสดุ / ห้องปฏิบัติการ','โหลดเซลล์ / เซนเซอร์ / ระบบเก็บข้อมูล','การติดตั้ง / ฝึกอบรม / สนับสนุนทางเทคนิค']
    } : {category:'Equipment category',requirements:'Requirements',enquiry:'AN-THAI enquiry',labels:['Name','Company','Email','Phone','Request'],status:'Your enquiry is prepared for info@an-thai.com. Send it from your email app, or reach us via info@an-thai.com, WhatsApp (+66 90 292 1749), LINE (https://line.me/ti/p/p0_XsfILmH), or WeChat (James2021). This website does not transmit the form or create a customer record.'};
    var qParams = new URLSearchParams(window.location.search);
    var qTypes = {testing:'Engineering services','data-center':'Engineering services',engineering:'Engineering services',equipment:'Testing instruments',instruments:'Testing instruments',steel:'Steel / space-structure cooperation',powder:'Cement & mining equipment cooperation',cement:'Cement & mining equipment cooperation',mining:'Cement & mining equipment cooperation'};
    if (quoteForm.elements && quoteForm.elements.requestType && Object.prototype.hasOwnProperty.call(qTypes, qParams.get('type'))) {
      quoteForm.elements.requestType.value = qTypes[qParams.get('type')];
    }
    var qCatIndex = Object.keys(CATEGORY_MAP).indexOf(qParams.get('category'));
    var qCat = qCatIndex >= 0 ? (qCopy.categories && qCopy.categories[qCatIndex] ? qCopy.categories[qCatIndex] : CATEGORY_MAP[qParams.get('category')]) : null;
    if (['equipment','instruments'].indexOf(qParams.get('type')) !== -1 && qCat && quoteForm.elements && quoteForm.elements.message) {
      quoteForm.elements.message.value = qCopy.category + ': ' + qCat + '\n\n' + qCopy.requirements + ': ';
    }
    quoteForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var data = new FormData(quoteForm);
      var type = (quoteForm.elements && quoteForm.elements.requestType && quoteForm.elements.requestType.selectedOptions && quoteForm.elements.requestType.selectedOptions[0] && quoteForm.elements.requestType.selectedOptions[0].textContent) || data.get('requestType') || qCopy.enquiry;
      var body = ['name','company','email','phone'].map(function (key, i) { return qCopy.labels[i] + ': ' + (data.get(key) || ''); }).join('\n') + '\n' + qCopy.labels[4] + ': ' + type + '\n\n' + (data.get('message') || '');
      var mailto = 'mailto:info@an-thai.com?subject=' + encodeURIComponent(qCopy.enquiry + ': ' + type) + '&body=' + encodeURIComponent(body);
      var noteEl = document.getElementById('enquiry-note');
      if (noteEl) noteEl.textContent = qCopy.status;
      window.location.href = mailto;
    });
    var qSubmit = quoteForm.querySelector ? quoteForm.querySelector('button[type="submit"]') : null;
    if (qSubmit) qSubmit.disabled = false;
  }
  if (aiCustomerServiceEnabled()) initAdapter();

  // Services Dropdown + Mobile Accordion + Conditional Updates
  (function () {
    var dBtn = document.getElementById('desktopServicesBtn');
    var dMenu = document.getElementById('desktopServicesMenu');
    function closeDesktopServices() {
      if (dBtn && dMenu) { dBtn.setAttribute('aria-expanded', 'false'); dMenu.hidden = true; }
    }
    if (dBtn && dMenu) {
      dBtn.addEventListener('click', function (e) {
        e.stopPropagation();
        var open = dBtn.getAttribute('aria-expanded') === 'true';
        dBtn.setAttribute('aria-expanded', open ? 'false' : 'true');
        dMenu.hidden = open;
      });
      document.addEventListener('click', function (e) {
        if (!dMenu.hidden && !e.target.closest('[data-services-dropdown]')) closeDesktopServices();
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && !dMenu.hidden) { closeDesktopServices(); dBtn.focus(); }
      });
    }

    var mSvcBtn = document.getElementById('mobileServicesBtn');
    var mSvcPanel = document.getElementById('mobileServicesPanel');
    if (mSvcBtn && mSvcPanel) {
      mSvcBtn.addEventListener('click', function () {
        var open = mSvcBtn.getAttribute('aria-expanded') === 'true';
        mSvcBtn.setAttribute('aria-expanded', open ? 'false' : 'true');
        mSvcPanel.hidden = open;
      });
    }

    if (typeof window.SourceRatingEmbedAdapter !== 'function' && Array.isArray(window.ANTHAI_PUBLISHED_UPDATES) && window.ANTHAI_PUBLISHED_UPDATES.length > 0) {
      renderPublicPosts(window.ANTHAI_PUBLISHED_UPDATES.filter(function (x) {
        return x && x.status === 'published';
      }).map(function (x) {
        return Object.assign({ visibility: 'public', publish_status: 'published' }, x);
      }), false);
    }
  })();

})();

// Phone layout stacks .tech-table rows; copy each column heading onto its cells.
if (typeof window.addEventListener === 'function') window.addEventListener('load', function () {
  document.querySelectorAll('.tech-table').forEach(function (table) {
    var heads = table.querySelectorAll('thead th');
    table.querySelectorAll('tbody tr').forEach(function (row) {
      Array.prototype.forEach.call(row.cells, function (cell, i) {
        if (heads[i]) cell.setAttribute('data-label', heads[i].textContent.trim());
      });
    });
    table.classList.add('is-stacked');
  });
});
