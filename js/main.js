'use strict';

/*
 * UI behaviour: burger menu, smooth scrolling with sticky-header offset,
 * active-section highlighting in the nav, scroll reveal animations,
 * and dynamic rendering of subject / project cards.
 */

(function () {
  var prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Subject and project data (keys point into lang/*.json) ---------- */

  var SUBJECTS = [
    { area: 'programming', items: [
      { key: 'progPrinciples1' }, { key: 'progPrinciples2' }, { key: 'oop' }, { key: 'algorithms' }
    ]},
    { area: 'systems', items: [
      { key: 'os' }, { key: 'architecture', progress: true }
    ]},
    { area: 'dataAi', items: [
      { key: 'databases' }, { key: 'ml' }, { key: 'ai', progress: true }
    ]},
    { area: 'webSoftware', items: [
      { key: 'webDev' }, { key: 'softwareEng', progress: true }, { key: 'ict' }
    ]},
    { area: 'mathematics', items: [
      { key: 'calculus' }, { key: 'linearAlgebra' }, { key: 'discrete' }, { key: 'statistics' }, { key: 'differential', progress: true }
    ]},
    { area: 'science', items: [
      { key: 'physics' }, { key: 'electrical', progress: true }
    ]},
    { area: 'humanities', items: [
      { key: 'languages' }, { key: 'history' }, { key: 'philosophy', progress: true }
    ]}
  ];

  var PROJECTS = [
    {
      key: 'p1',
      stack: ['Python', 'unittest'],
      link: 'https://github.com/Yeralim/Software-'
    },
    {
      key: 'p2',
      stack: ['PostgreSQL', 'PL/pgSQL'],
      link: 'https://github.com/Yeralim/Database-2025'
    },
    {
      key: 'p3',
      stack: ['Python', 'Django', 'Django REST Framework', 'JavaScript'],
      link: 'https://github.com/Yeralim/Web-Dev'
    },
    {
      key: 'p4',
      stack: ['Python', 'Pygame', 'PostgreSQL'],
      link: 'https://github.com/Yeralim/PP2'
    }
  ];

  /* ---------- Dynamic cards ---------- */

  function lookup(dict, key) {
    var node = dict;
    var parts = key.split('.');
    for (var i = 0; i < parts.length; i++) {
      if (node == null) return undefined;
      node = node[parts[i]];
    }
    return node;
  }

  function t(key) {
    // Reads from the current dictionary via a shared snapshot kept on window.
    var dict = window.AppI18n && window.AppI18n.currentDict;
    return dict ? lookup(dict, key) : '';
  }

  function renderSubjects() {
    var grid = document.getElementById('subjects-grid');
    if (!grid) return;
    grid.innerHTML = '';
    SUBJECTS.forEach(function (group) {
      var card = document.createElement('article');
      card.className = 'card reveal';

      var h3 = document.createElement('h3');
      h3.setAttribute('data-i18n', 'subjects.' + group.area);
      h3.textContent = t('subjects.' + group.area) || group.area;
      card.appendChild(h3);

      var ul = document.createElement('ul');
      ul.className = 'subject-list';
      group.items.forEach(function (item) {
        var li = document.createElement('li');
        li.className = 'subject-item';
        if (item.progress) {
          var badge = document.createElement('span');
          badge.className = 'badge';
          badge.setAttribute('data-i18n', 'subjects.inProgress');
          badge.textContent = t('subjects.inProgress') || 'In progress';
          li.appendChild(badge);
        }
        var wrap = document.createElement('div');
        var name = document.createElement('p');
        name.className = 'subject-name';
        name.setAttribute('data-i18n', 'subjects.' + item.key + '.name');
        name.textContent = t('subjects.' + item.key + '.name') || item.key;
        var desc = document.createElement('p');
        desc.className = 'subject-desc';
        desc.setAttribute('data-i18n', 'subjects.' + item.key + '.desc');
        desc.textContent = t('subjects.' + item.key + '.desc') || '';
        wrap.appendChild(name);
        wrap.appendChild(desc);
        li.appendChild(wrap);
        ul.appendChild(li);
      });
      card.appendChild(ul);
      grid.appendChild(card);
    });
  }

  function renderProjects() {
    var grid = document.getElementById('projects-grid');
    if (!grid) return;
    grid.innerHTML = '';
    PROJECTS.forEach(function (project) {
      var card = document.createElement('article');
      card.className = 'card project-card reveal';

      var h3 = document.createElement('h3');
      h3.setAttribute('data-i18n', 'projects.' + project.key + '.name');
      h3.textContent = t('projects.' + project.key + '.name') || project.key;
      card.appendChild(h3);

      var desc = document.createElement('p');
      desc.setAttribute('data-i18n', 'projects.' + project.key + '.desc');
      desc.textContent = t('projects.' + project.key + '.desc') || '';
      card.appendChild(desc);

      var stackWrap = document.createElement('div');
      stackWrap.className = 'stack-tags';
      var label = document.createElement('span');
      label.className = 'stack-label';
      label.setAttribute('data-i18n', 'projects.stack');
      label.textContent = t('projects.stack') || 'Stack';
      stackWrap.appendChild(label);
      project.stack.forEach(function (tech) {
        var tag = document.createElement('span');
        tag.className = 'tag';
        tag.textContent = tech;
        stackWrap.appendChild(tag);
      });
      card.appendChild(stackWrap);

      var link = document.createElement('a');
      link.className = 'project-link';
      link.href = project.link;
      link.target = '_blank';
      link.rel = 'noopener';
      link.setAttribute('data-i18n', 'projects.view');
      link.textContent = t('projects.view') || 'View on GitHub';
      card.appendChild(link);

      grid.appendChild(card);
    });
  }

  function renderDynamic() {
    renderSubjects();
    renderProjects();
    // Re-apply translations to freshly created nodes.
    if (window.AppI18n) window.AppI18n.refresh && window.AppI18n.refresh();
    observeReveals();
  }

  /* ---------- Burger menu ---------- */

  function initMenu() {
    var burger = document.getElementById('burger');
    var nav = document.getElementById('site-nav');
    if (!burger || !nav) return;

    function setOpen(open) {
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      nav.classList.toggle('open', open);
      document.body.classList.toggle('menu-open', open);
      burger.setAttribute('aria-label', open
        ? (t('header.menuClose') || 'Close menu')
        : (t('header.menuOpen') || 'Open menu'));
      var labelKey = open ? 'header.menuClose' : 'header.menuOpen';
      if (window.AppI18n) window.AppI18n.bindAriaLabel(burger, labelKey);
    }

    burger.addEventListener('click', function () {
      setOpen(burger.getAttribute('aria-expanded') !== 'true');
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setOpen(false);
    });
  }

  /* ---------- Smooth scroll ---------- */

  function initSmoothScroll() {
    var header = document.querySelector('.site-header');
    document.querySelectorAll('a[href^="#"]').forEach(function (link) {
      link.addEventListener('click', function (e) {
        var id = link.getAttribute('href').slice(1);
        var target = document.getElementById(id);
        if (!target) return;
        e.preventDefault();
        var offset = header ? header.offsetHeight : 0;
        var top = target.getBoundingClientRect().top + window.pageYOffset - offset;
        window.scrollTo({ top: top, behavior: prefersReducedMotion ? 'auto' : 'smooth' });
        history.replaceState(null, '', '#' + id);
      });
    });
  }

  /* ---------- Active section highlight ---------- */

  function initActiveSection() {
    var links = document.querySelectorAll('.site-nav a[href^="#"]');
    var byId = {};
    links.forEach(function (link) {
      byId[link.getAttribute('href').slice(1)] = link;
    });

    if ('IntersectionObserver' in window) {
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          links.forEach(function (l) { l.classList.remove('active'); });
          var link = byId[entry.target.id];
          if (link) link.classList.add('active');
        });
      }, { rootMargin: '-40% 0px -55% 0px' });

      Object.keys(byId).forEach(function (id) {
        var section = document.getElementById(id);
        if (section) observer.observe(section);
      });
    }
  }

  /* ---------- Scroll reveal animations ---------- */

  var revealObserver = null;

  function observeReveals() {
    var items = document.querySelectorAll('.reveal:not(.revealed)');
    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      items.forEach(function (el) { el.classList.add('revealed'); });
      return;
    }
    if (!revealObserver) {
      revealObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('revealed');
            revealObserver.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12 });
    }
    items.forEach(function (el) { revealObserver.observe(el); });
  }

  /* ---------- Init ---------- */

  document.addEventListener('DOMContentLoaded', function () {
    initMenu();
    initSmoothScroll();
    initActiveSection();
    // Wait for the first dictionary, then render translated dynamic cards.
    if (window.AppI18n) {
      window.AppI18n.onReady(function () {
        renderDynamic();
      });
    }
  });
})();
