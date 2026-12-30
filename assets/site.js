// Progressive enhancement. Content, links, definitions and citations are native HTML.
(() => {
  'use strict';
  const one = (selector, node = document) => node.querySelector(selector);
  const all = (selector, node = document) => [...node.querySelectorAll(selector)];
  const base = document.body.dataset.root || '';
  const hash = () => {
    try {
      return decodeURIComponent(location.hash.slice(1));
    } catch {
      return '';
    }
  };
  const el = (tag, text, cls) => {
    const element = document.createElement(tag);
    element.textContent = text;
    if (cls) element.className = cls;
    return element;
  };
  const normalize = (input) =>
    input
      .normalize('NFKC')
      .toLowerCase()
      .replace(/[ァ-ヶ]/g, (ch) => String.fromCharCode(ch.charCodeAt(0) - 96))
      .replace(/[・ー.\s,、。––−—‐\-「」()（）]/g, '');
  const split = (input) =>
    input
      .trim()
      .split(/[\s　]+/)
      .map(normalize)
      .filter(Boolean);

  const menu = one('.hamburger');
  document.addEventListener('click', (e) => {
    if (menu.open && (!menu.contains(e.target) || e.target.closest('a'))) menu.open = false;
  });
  document.addEventListener('keydown', (e) => {
    if (menu.open && e.key === 'Escape') {
      menu.open = false;
      one('summary', menu).focus();
    }
  });
  document.addEventListener('focusin', (e) => {
    if (menu.open && !menu.contains(e.target)) menu.open = false;
  });

  for (const modal of all('dialog')) {
    one('[data-close]', modal)?.addEventListener('click', () => modal.close());
    modal.addEventListener('click', (e) => {
      if (e.target !== modal) return;
      const r = modal.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
        modal.close();
    });
  }
  const finder = one('#finder');
  const box = one('#searchBox');
  const status = one('.search-status');
  const results = one('.search-results');
  let records;
  function doSearch() {
    results.replaceChildren();
    const q = split(box.value);
    if (!q.length) {
      status.textContent = 'キーワードから探す';
      for (const name of ['独立', '台湾海峡', '石油', '1962年', '革命', '国交', '制裁']) {
        const b = el('button', name, 'suggestion');
        b.addEventListener('click', () => {
          box.value = name;
          doSearch();
          box.focus();
        });
        results.append(b);
      }
      return;
    }
    // A search for 1991年 should also find a table cell beginning with 1991.
    const query = q.map((t) => t.replace(/^([12]\d{3})年$/, '$1'));
    records ||= (window.studyIndex || []).map(([kind, title, note, url, text]) => ({
      kind,
      title,
      note,
      url,
      head: normalize(title),
      context: normalize(note),
      body: normalize(text),
    }));
    const hits = [];
    for (const item of records) {
      const weights = query.map((term) =>
        item.head === term
          ? 32
          : item.head.includes(term)
            ? 16
            : item.context.includes(term)
              ? 8
              : item.body.includes(term)
                ? 2
                : 0,
      );
      if (!weights.includes(0)) hits.push({ ...item, score: weights.reduce((a, b) => a + b, 0) });
    }
    hits.sort((a, b) => b.score - a.score);
    status.textContent = hits.length
      ? hits.length + '件見つかりました'
      : '一致する項目がありません。短い言葉や西暦でお試しください。';
    for (const hit of hits) {
      const a = el('a', '', 'hit');
      a.href = base + hit.url;
      const text = el('span', '', 'hit-body');
      text.append(el('strong', hit.title), el('small', hit.note));
      a.append(el('span', hit.kind, 'hit-kind'), text, el('span', '→', 'hit-arrow'));
      a.addEventListener('click', () => {
        finder.close();
        if (a.hash) revealTarget(a.hash.slice(1));
      });
      results.append(a);
    }
    results.scrollTop = 0;
  }
  function find() {
    if (one('dialog[open]')) return;
    menu.open = false;
    box.value = '';
    doSearch();
    finder.showModal();
    box.focus();
  }
  one('.search-open').addEventListener('click', find);
  box.addEventListener('input', doSearch);
  box.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.isComposing && one('.hit', results)) {
      e.preventDefault();
      one('.hit', results).click();
    }
  });
  document.addEventListener('keydown', (e) => {
    if (
      e.key === '/' &&
      !e.metaKey &&
      !e.ctrlKey &&
      !e.altKey &&
      !e.isComposing &&
      !e.target.closest('input,textarea,select,[contenteditable]') &&
      !one('dialog[open]')
    ) {
      e.preventDefault();
      find();
    }
  });

  // Course selection stays in the URL, so a link opens the correct static section.
  const tabs = one('.course-switch');
  function switchCourse() {
    if (!tabs) return;
    const links = all('[data-tab]', tabs);
    const key = links.some((a) => a.dataset.tab === hash()) ? hash() : tabs.dataset.default;
    links.forEach((a) => {
      if (a.dataset.tab === key) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    all('[data-group]').forEach((group) => {
      group.hidden = key !== 'all' && group.dataset.group !== key;
    });
  }
  if (tabs) {
    switchCourse();
    tabs.addEventListener('click', (e) => {
      const link = e.target.closest('[data-tab]');
      if (!link || e.metaKey || e.altKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      if (hash() !== link.dataset.tab) history.pushState(null, '', link.hash);
      switchCourse();
    });
  }

  const wordInput = one('.word-filter input');
  function filterWords() {
    const items = all('.definition');
    const q = split(wordInput.value);
    let count = 0;
    for (const entry of items) {
      const text = normalize(one('h2', entry).textContent + one('p', entry).textContent);
      const match = q.every((term) => text.includes(term));
      entry.hidden = !match;
      if (match) count++;
    }
    one('.word-count').textContent = q.length
      ? count + ' / ' + items.length + '語'
      : '全' + items.length + '語';
    one('.no-words').hidden = count !== 0;
  }
  if (wordInput) {
    wordInput.addEventListener('input', filterWords);
    filterWords();
  }
  function revealTarget(id) {
    try {
      id = decodeURIComponent(id);
    } catch {
      return;
    }
    const goal = document.getElementById(id);
    if (!goal) return;
    if (id.startsWith('term-') && wordInput && goal.hidden) {
      wordInput.value = '';
      filterWords();
    }
    if (id.startsWith('ref-') || goal.matches('details')) {
      const details = goal.closest('details');
      if (details) details.open = true;
    }
  }
  function updateHash() {
    switchCourse();
    const key = hash();
    revealTarget(key);
    if (key.startsWith('ref-') || key.startsWith('term-')) {
      requestAnimationFrame(() => document.getElementById(key)?.scrollIntoView({ block: 'center' }));
    }
  }
  all('a.ref').forEach((link) =>
    link.addEventListener('click', (e) => {
      if (!e.metaKey && !e.ctrlKey) revealTarget(link.hash.slice(1));
    }),
  );
  addEventListener('hashchange', updateHash);
  addEventListener('popstate', switchCourse);
  updateHash();

  // Both scales are laid out in the document if scripts are unavailable.
  for (const group of all('.map-choice')) {
    const options = all('button', group);
    function selectMap(target) {
      for (const button of options) {
        button.setAttribute('aria-pressed', String(target === button));
        document.getElementById(button.getAttribute('aria-controls')).hidden = target !== button;
      }
    }
    for (const button of options) button.addEventListener('click', () => selectMap(button));
    selectMap(options[0]);
  }

  // SVG layers stay crisp in the enlarged, horizontally scrollable map.
  const mapViewer = one('#big-map');
  all('.map-open').forEach((button) => {
    button.addEventListener('click', () => {
      const figure = button.closest('.map-box');
      const stage = one('.map-scroll', mapViewer);
      const copy = one('.map-graphic', figure).cloneNode(true);
      for (const field of all('.legend input', figure)) {
        const layer = one('.layer-' + field.value, copy);
        if (layer) layer.hidden = !field.checked;
      }
      stage.replaceChildren(copy);
      one('h2', mapViewer).textContent = one('.map-line strong', figure).textContent;
      one('p', mapViewer).textContent = one('figcaption', figure).textContent.replace('地図の出典', '');
      mapViewer.dataset.theme = figure.closest('[data-theme]').dataset.theme;
      mapViewer.showModal();
      const stageSvg = one('.places', stage);
      const marks = all('.focus-city circle', stage);
      const fraction = marks.length
        ? marks.reduce((total, c) => total + Number(c.getAttribute('cx')), 0) /
          marks.length /
          stageSvg.viewBox.baseVal.width
        : 0.5;
      stage.scrollLeft = stage.scrollWidth * fraction - stage.clientWidth / 2;
    });
  });

  const reader = one('#reader');
  if (!reader) return;
  const toggle = one('.view-mode');
  const gallery = one('.panels');
  toggle.addEventListener('click', () => {
    const text = gallery.classList.toggle('reading-text');
    toggle.setAttribute('aria-pressed', String(text));
    one('span', toggle).textContent = text ? '漫画で読む' : '文字で読む';
  });
  const panels = all('.panel');
  const previous = one('.frame-back', reader);
  const next = one('.frame-next', reader);
  const photo = one('.reader-frame img', reader);
  const dots = one('.reader-dots', reader);
  let pos = 0;
  panels.forEach(() => dots.append(el('i', '')));
  function present(n) {
    pos = n;
    const panel = panels[n];
    const img = one('img', panel);
    photo.alt = img.alt;
    photo.src = img.src;
    one('.reader-meta', reader).textContent =
      n + 1 + ' / ' + panels.length + '　' + one('.point > span', panel).textContent;
    one('.reader-caption', reader).replaceChildren(one('.voice', panel).cloneNode(true));
    previous.disabled = !n;
    one('span', next).textContent = n === panels.length - 1 ? '年表へ' : '次のコマ';
    [...dots.children].forEach((it, i) => it.classList.toggle('on', i === n));
    reader.scrollTop = 0;
  }
  panels.forEach((panel, n) =>
    one('.panel-art', panel).addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      present(n);
      reader.showModal();
    }),
  );
  function advance() {
    if (pos < panels.length - 1) present(pos + 1);
    else {
      reader.close();
      location.hash = 'timeline';
      one('#timeline').scrollIntoView();
    }
  }
  function back() {
    if (pos > 0) present(pos - 1);
  }
  previous.addEventListener('click', back);
  next.addEventListener('click', advance);
  reader.addEventListener('keydown', (e) => {
    if (e.altKey || e.metaKey || e.ctrlKey) return;
    if (e.key === 'ArrowLeft') {
      e.preventDefault();
      back();
    }
    if (e.key === 'ArrowRight') {
      e.preventDefault();
      advance();
    }
  });
  let touch;
  reader.addEventListener(
    'touchstart',
    (e) => {
      touch = e.touches.length === 1 ? e.touches[0] : null;
    },
    { passive: true },
  );
  reader.addEventListener(
    'touchend',
    (e) => {
      if (!touch || e.touches.length) return;
      const dx = e.changedTouches[0].clientX - touch.clientX;
      const dy = e.changedTouches[0].clientY - touch.clientY;
      if (
        Math.abs(dx) > 50 &&
        Math.abs(dx) > Math.abs(dy) * 1.8 &&
        (window.visualViewport?.scale ?? 1) <= 1
      ) {
        if (dx < 0) advance();
        else back();
      }
      touch = null;
    },
    { passive: true },
  );
})();
