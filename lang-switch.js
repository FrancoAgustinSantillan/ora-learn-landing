// Selector de idioma ES | EN. Se arma solo con los <link rel="alternate" hreflang="..."> del <head>:
// si la página tiene versión en otro idioma, muestra los dos idiomas, con el actual marcado; si no, no muestra nada.
// El otro idioma es un <a href> real (rastreable por buscadores), no un botón con JavaScript.
(function () {
  var LANGS = {
    es: { code: 'ES', name: 'Español', label: 'Ver esta página en español' },
    en: { code: 'EN', name: 'English', label: 'View this page in English' }
  };
  function current() {
    return (document.documentElement.lang || 'es').toLowerCase().split('-')[0];
  }

  function find() {
    var cur = current();
    var links = document.querySelectorAll('link[rel="alternate"][hreflang]');
    for (var i = 0; i < links.length; i++) {
      var l = (links[i].getAttribute('hreflang') || '').toLowerCase().split('-')[0];
      if (l !== cur && LANGS[l] && links[i].getAttribute('href')) {
        var href = links[i].getAttribute('href');
        try { // en previews y local el link debe quedarse en el mismo sitio
          var u = new URL(href, location.href);
          if (u.hostname === 'ora-learn.com' || u.hostname === 'www.ora-learn.com') href = u.pathname + u.search + u.hash;
        } catch (e) {}
        return { lang: l, href: href };
      }
    }
    return null;
  }

  function position(a) {
    // Debajo del navbar (que es sticky): usa su alto real.
    var nav = document.querySelector('.ora-nav');
    if (!nav) return;
    var bottom = nav.getBoundingClientRect().bottom;
    var top = nav.offsetHeight ? nav.offsetHeight - 10 : bottom - 10;
    a.style.setProperty('--lang-switch-top', Math.max(top, 56) + 'px');
  }

  function init() {
    if (document.querySelector('.lang-switch')) return;
    var alt = find();
    if (!alt) return;
    var cur = alt.lang === 'es' ? 'en' : 'es';
    var a = document.createElement('div');
    a.className = 'lang-switch';
    a.setAttribute('role', 'group');
    a.setAttribute('aria-label', cur === 'es' ? 'Idioma' : 'Language');
    a.setAttribute('data-active', cur);

    var lens = document.createElement('span');
    lens.className = 'lang-switch__lens';
    lens.setAttribute('aria-hidden', 'true');
    a.appendChild(lens);

    ['es', 'en'].forEach(function (l) {
      var isCur = l === cur;
      var o = document.createElement(isCur ? 'span' : 'a');
      o.className = 'lang-switch__opt';
      o.lang = l;
      o.title = LANGS[l].name;
      o.textContent = LANGS[l].code;
      if (isCur) {
        o.setAttribute('aria-current', 'true');
      } else {
        o.href = alt.href;
        o.setAttribute('hreflang', l);
        o.setAttribute('aria-label', LANGS[l].label);
        o.addEventListener('click', function (e) {
          try { localStorage.setItem('ora-lang', l); } catch (err) {}
          // Abrir en otra pestaña, o sin animaciones: el link se comporta como siempre.
          if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
          if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
          e.preventDefault();
          a.classList.add('is-moving');
          a.setAttribute('data-active', l);
          setTimeout(function () { location.href = o.href; }, 260);
        });
      }
      a.appendChild(o);
    });
    // Al volver con "atrás", el navegador puede mostrar la página guardada: dejar la lente en su lugar.
    window.addEventListener('pageshow', function () {
      a.classList.remove('is-moving');
      a.setAttribute('data-active', cur);
    });
    document.body.appendChild(a);
    position(a);
    window.addEventListener('resize', function () { position(a); });
    // El navbar de la home se dibuja después (runtime): reajustar cuando aparece o cambia.
    var tries = 0;
    var t = setInterval(function () { position(a); if (++tries > 20) clearInterval(t); }, 250);
    if (window.ResizeObserver) {
      var nav = document.querySelector('.ora-nav');
      if (nav) new ResizeObserver(function () { position(a); }).observe(nav);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  // Si el navbar/body se vuelve a dibujar, el botón sigue siendo hijo de <body> y no se pierde.
  window.addEventListener('load', init);
})();
