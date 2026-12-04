// 404 page: small self-contained i18n (en, ru, kk)
(function () {
  'use strict';
  var T = {
    en: { title: 'Page not found', text: 'The page you are looking for does not exist.', home: 'Back to Home' },
    ru: { title: 'Страница не найдена', text: 'Запрашиваемая страница не существует.', home: 'На главную' },
    kk: { title: 'Бет табылмады', text: 'Сіз іздеген бет жоқ.', home: 'Басты бетке' }
  };
  function detect() {
    var p = new URLSearchParams(window.location.search).get('lang');
    var saved = null;
    try { saved = localStorage.getItem('lang'); } catch (e) {}
    var nav = (navigator.language || 'en').slice(0, 2).toLowerCase();
    if (p && T[p]) return p;
    if (saved && T[saved]) return saved;
    if (T[nav]) return nav;
    return 'en';
  }
  var lang = detect();
  document.documentElement.lang = lang;
  var dict = T[lang];
  document.title = '404 - ' + dict.title;
  var els = document.querySelectorAll('[data-i18n]');
  for (var i = 0; i < els.length; i++) {
    var k = els[i].getAttribute('data-i18n');
    if (dict[k]) els[i].textContent = dict[k];
  }
  try { localStorage.setItem('lang', lang); } catch (e) {}
})();
