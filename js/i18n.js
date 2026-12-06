'use strict';

/*
 * i18n: language detection, loading JSON dictionaries and applying
 * translations to elements marked with data-i18n / data-i18n-* attributes.
 *
 * Priority: ?lang= URL parameter > localStorage("lang") > browser language > "en".
 * Missing keys fall back to English with a console warning.
 */

(function () {
  // Bump together with ?v= in index.html after each deploy so browsers fetch fresh files.
  var ASSET_VERSION = '20261206b';

  var SUPPORTED = ['kk', 'ru', 'en'];
  var FALLBACK = 'en';
  var cache = {};      // lang -> parsed dictionary
  var current = FALLBACK;
  var enDict = null;

  function fetchDict(lang) {
    if (cache[lang]) return Promise.resolve(cache[lang]);
    return fetch('lang/' + lang + '.json?v=' + ASSET_VERSION)
      .then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        return res.json();
      })
      .then(function (dict) {
        cache[lang] = dict;
        return dict;
      });
  }

  function detectLanguage() {
    // 1. ?lang= parameter
    var param = new URLSearchParams(window.location.search).get('lang');
    if (param && SUPPORTED.indexOf(param.toLowerCase()) !== -1) {
      return param.toLowerCase();
    }
    // 2. saved choice
    try {
      var saved = localStorage.getItem('lang');
      if (saved && SUPPORTED.indexOf(saved) !== -1) return saved;
    } catch (e) { /* storage unavailable */ }
    // 3. browser languages (e.g. "kk-KZ", "ru-RU")
    var prefs = navigator.languages || [navigator.language || 'en'];
    for (var i = 0; i < prefs.length; i++) {
      var code = String(prefs[i]).slice(0, 2).toLowerCase();
      if (SUPPORTED.indexOf(code) !== -1) return code;
    }
    return FALLBACK;
  }

  function lookup(dict, key) {
    var parts = key.split('.');
    var node = dict;
    for (var i = 0; i < parts.length; i++) {
      if (node == null || typeof node !== 'object') return undefined;
      node = node[parts[i]];
    }
    return node;
  }

  function apply(lang) {
    var dict = cache[lang];
    var nodes = document.querySelectorAll('[data-i18n], [data-i18n-alt], [data-i18n-aria-label], [data-i18n-placeholder], [data-i18n-title]');
    nodes.forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      if (key) {
        var text = lookup(dict, key);
        var enText = enDict ? lookup(enDict, key) : undefined;
        if (typeof text === 'string') {
          el.textContent = text;
        } else if (typeof enText === 'string') {
          el.textContent = enText;
          console.warn('i18n: missing key "' + key + '" in lang/' + lang + '.json, using English');
        } else {
          console.warn('i18n: unknown key "' + key + '"');
        }
        // no return here: the same element may also have translated attributes
      }
      // attribute translations
      ['alt', 'aria-label', 'placeholder', 'title'].forEach(function (attr) {
        var aKey = el.getAttribute('data-i18n-' + attr);
        if (!aKey) return;
        var val = lookup(dict, aKey);
        var enVal = enDict ? lookup(enDict, aKey) : undefined;
        if (typeof val === 'string') {
          el.setAttribute(attr, val);
        } else if (typeof enVal === 'string') {
          el.setAttribute(attr, enVal);
          console.warn('i18n: missing key "' + aKey + '" in lang/' + lang + '.json, using English');
        }
      });
    });

    // Page title and meta description (NFR-08, AC-02)
    var title = lookup(dict, 'meta.title');
    if (typeof title === 'string') document.title = title;
    var metaDesc = document.querySelector('meta[name="description"]');
    var desc = lookup(dict, 'meta.description');
    if (metaDesc && typeof desc === 'string') metaDesc.setAttribute('content', desc);

    // Show which language is active (visually and for screen readers)
    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      var isActive = btn.getAttribute('data-lang') === lang;
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    });

    document.documentElement.lang = lang;
    document.dispatchEvent(new CustomEvent('langchange', { detail: { lang: lang } }));
    readyCallbacks.splice(0).forEach(function (fn) { fn(); });
  }

  function showNotice() {
    var notice = document.getElementById('load-notice');
    if (notice) notice.hidden = false;
  }

  function sectionInView() {
    if (window.scrollY < 10) return null; // at the top: nothing to keep in place
    var sections = document.querySelectorAll('main > section');
    for (var i = 0; i < sections.length; i++) {
      if (sections[i].getBoundingClientRect().bottom > 80) return sections[i];
    }
    return null;
  }

  function setLanguage(lang) {
    if (SUPPORTED.indexOf(lang) === -1) lang = FALLBACK;

    Promise.all([fetchDict(FALLBACK), fetchDict(lang)])
      .then(function (results) {
        enDict = results[0];
        // Switch only after the dictionary loaded, so a failed load keeps the current language.
        current = lang;
        try { localStorage.setItem('lang', lang); } catch (e) { /* ignore */ }
        var notice = document.getElementById('load-notice');
        if (notice) notice.hidden = true;

        // Keep the section the visitor is reading at the same place on screen:
        // translated text above it can be longer or shorter and would push it.
        var anchor = sectionInView();
        var topBefore = anchor ? anchor.getBoundingClientRect().top : 0;
        apply(lang);
        if (anchor) {
          window.scrollBy(0, anchor.getBoundingClientRect().top - topBefore);
        }
      })
      .catch(function () {
        // A dictionary failed to load: keep the current language and notify.
        showNotice();
        console.warn('i18n: could not load a translation file');
      });
  }

  function init() {
    var start = detectLanguage();

    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setLanguage(btn.getAttribute('data-lang'));
      });
    });

    setLanguage(start);
  }

  // Latest successfully loaded dictionary for the current language.
  var readyCallbacks = [];

  function onReady(fn) {
    if (cache[current]) { fn(); return; }
    readyCallbacks.push(fn);
  }

  function refresh() {
    if (cache[current]) apply(current);
  }

  function bindAriaLabel(el, key) {
    var val = cache[current] ? lookup(cache[current], key) : undefined;
    if (typeof val === 'string') el.setAttribute('aria-label', val);
  }

  window.AppI18n = {
    init: init,
    setLanguage: setLanguage,
    refresh: refresh,
    onReady: onReady,
    bindAriaLabel: bindAriaLabel,
    get current() { return current; },
    get currentDict() { return cache[current] || null; }
  };

  // Start translating as soon as the DOM is ready. Bolt's version defined init()
  // but never called it, so the language buttons and dynamic cards did nothing.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
