
document.addEventListener('DOMContentLoaded', () => {
  /* ---- menu de telemóvel ---------------------------------------------- */
  const nav = document.querySelector('.main-navigation');
  const toggle = document.querySelector('.menu-toggle');
  if (nav && toggle) {
    toggle.tabIndex = 0;
    toggle.setAttribute('role', 'button');
    toggle.setAttribute('aria-expanded', 'false');
    const action = () => {
      const v = nav.classList.toggle('toggled');
      toggle.setAttribute('aria-expanded', v);
    };
    toggle.addEventListener('click', action);
    toggle.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); action(); }
    });
  }

  /* ---- galeria: imagem grande com navegação --------------------------- */
  const IMAGEM = /\.(?:jpeg|jpg|png|gif|webp)$/i;
  const ligacoes = [...document.querySelectorAll('a.ngg-fancybox[href]')]
    .filter(a => IMAGEM.test(a.getAttribute('href')));
  if (!ligacoes.length) return;

  const lang = (document.documentElement.lang || 'pt').slice(0, 2).toLowerCase();
  const T = {
    pt: { fechar: 'Fechar', anterior: 'Fotografia anterior', seguinte: 'Fotografia seguinte', de: 'de' },
    en: { fechar: 'Close', anterior: 'Previous photo', seguinte: 'Next photo', de: 'of' },
    fr: { fechar: 'Fermer', anterior: 'Photo précédente', seguinte: 'Photo suivante', de: 'sur' }
  }[lang] || { fechar: 'Fechar', anterior: 'Anterior', seguinte: 'Seguinte', de: 'de' };

  // cada galeria da página é um grupo, pelo atributo rel
  const grupos = new Map();
  ligacoes.forEach(a => {
    const chave = a.getAttribute('rel') || 'galeria';
    if (!grupos.has(chave)) grupos.set(chave, []);
    grupos.get(chave).push(a);
  });

  let caixa, imagem, contador, grupo = [], indice = 0;

  function construir() {
    caixa = document.createElement('dialog');
    caixa.id = 'lightbox-recovered';
    caixa.tabIndex = -1;
    caixa.innerHTML =
      '<button class="lb-fechar" aria-label="' + T.fechar + '">&times;</button>' +
      '<button class="lb-anterior" aria-label="' + T.anterior + '">&#8249;</button>' +
      '<img alt="">' +
      '<button class="lb-seguinte" aria-label="' + T.seguinte + '">&#8250;</button>' +
      '<p class="lb-contador" aria-live="polite"></p>';
    document.body.append(caixa);
    imagem = caixa.querySelector('img');
    contador = caixa.querySelector('.lb-contador');

    caixa.querySelector('.lb-fechar').onclick = () => caixa.close();
    caixa.querySelector('.lb-anterior').onclick = e => { e.stopPropagation(); andar(-1); };
    caixa.querySelector('.lb-seguinte').onclick = e => { e.stopPropagation(); andar(1); };
    caixa.addEventListener('click', e => { if (e.target === caixa) caixa.close(); });
    caixa.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') { e.preventDefault(); andar(-1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); andar(1); }
    });

    // arrastar o dedo no telemóvel
    let x0 = null;
    caixa.addEventListener('touchstart', e => { x0 = e.changedTouches[0].clientX; }, { passive: true });
    caixa.addEventListener('touchend', e => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) andar(dx < 0 ? 1 : -1);
      x0 = null;
    }, { passive: true });
  }

  function precarregar(i) {
    const a = grupo[(i + grupo.length) % grupo.length];
    if (a) { const p = new Image(); p.src = a.href; }
  }

  function mostrar(i) {
    indice = (i + grupo.length) % grupo.length;
    const a = grupo[indice];
    imagem.src = a.href;
    imagem.alt = a.querySelector('img')?.alt || '';
    const varias = grupo.length > 1;
    contador.textContent = varias ? (indice + 1) + ' ' + T.de + ' ' + grupo.length : '';
    caixa.querySelector('.lb-anterior').hidden = !varias;
    caixa.querySelector('.lb-seguinte').hidden = !varias;
    if (varias) { precarregar(indice + 1); precarregar(indice - 1); }
  }

  const andar = d => mostrar(indice + d);

  ligacoes.forEach(a => {
    a.addEventListener('click', e => {
      e.preventDefault();
      if (!caixa) construir();
      grupo = grupos.get(a.getAttribute('rel') || 'galeria');
      mostrar(grupo.indexOf(a));
      caixa.showModal();
      caixa.focus();
    });
  });
});
