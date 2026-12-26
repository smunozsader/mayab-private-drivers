#!/usr/bin/env node
/**
 * Escribe dentro de <div id="app"> de cada home (/, /es/, /fr/, /it/) una
 * versión en HTML plano del contenido principal de la página.
 *
 * Por qué existe: la home es un single-page app; todo su texto se pinta con
 * JavaScript (render()). Google ejecuta JS, pero los rastreadores de los
 * asistentes de IA (ChatGPT, Claude, Perplexity) y muchas vistas previas casi
 * nunca lo hacen: veían una página vacía. Con este bloque ven el mismo texto
 * (servicios, destinos, preguntas frecuentes, pagos, contacto, reseñas).
 *
 * Para el visitante no cambia nada: render() reemplaza el contenido de
 * #app al cargar, antes de que se pinte la página.
 *
 * Fuente única de verdad: lee ALL_T, DESTINOS, REVIEWS, WA_NUMBER, EMAIL y
 * TOUR_PAGES del propio <script> de cada archivo. Después de editar textos
 * de la home, correr:  node scripts/build-static-fallback.js
 * (se puede correr las veces que sea; reemplaza el bloque anterior).
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');
const FILES = { en: 'index.html', es: 'es/index.html', fr: 'fr/index.html', it: 'it/index.html' };
const START = '<!-- static-fallback:start (generado por scripts/build-static-fallback.js; render() lo reemplaza al cargar) -->';
const END = '<!-- static-fallback:end -->';

// Textos propios del bloque (los demás vienen de ALL_T).
const EXTRA = {
  en: { contact: 'WhatsApp or phone', email: 'Email', tourPage: 'tour page', quote: 'Request a quote', languagesLine: 'Service in English and Spanish.' },
  es: { contact: 'WhatsApp o teléfono', email: 'Correo', tourPage: 'página del tour', quote: 'Pide tu cotización', languagesLine: 'Atención en español e inglés.' },
  fr: { contact: 'WhatsApp ou téléphone', email: 'E-mail', tourPage: 'page du circuit', quote: 'Demander un devis', languagesLine: 'Service en anglais et en espagnol.' },
  it: { contact: 'WhatsApp o telefono', email: 'E-mail', tourPage: 'pagina del tour', quote: 'Richiedi un preventivo', languagesLine: 'Servizio in inglese e spagnolo.' },
};

function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

// Toma el literal que sigue a "var NAME =" (objeto, arreglo o string) y lo evalúa.
function readVar(src, name) {
  const re = new RegExp('var ' + name + '\\s*=\\s*');
  const m = re.exec(src);
  if (!m) throw new Error('No encontré var ' + name);
  let i = m.index + m[0].length;
  const open = src[i];
  if (open === '"') {
    const end = src.indexOf('"', i + 1);
    return JSON.parse(src.slice(i, end + 1));
  }
  const close = open === '{' ? '}' : open === '[' ? ']' : null;
  if (!close) throw new Error('Literal inesperado para ' + name);
  let depth = 0, inStr = null;
  for (let j = i; j < src.length; j++) {
    const c = src[j];
    if (inStr) {
      if (c === '\\') { j++; continue; }
      if (c === inStr) inStr = null;
      continue;
    }
    if (c === '"' || c === "'") { inStr = c; continue; }
    if (c === open) depth++;
    else if (c === close) {
      depth--;
      if (depth === 0) return vm.runInNewContext('(' + src.slice(i, j + 1) + ')');
    }
  }
  throw new Error('No cerró el literal de ' + name);
}

function stripArrow(s) { return String(s).replace(/\s*→\s*$/, ''); }

function buildBlock(src, lang) {
  const ALL_T = readVar(src, 'ALL_T');
  const t = ALL_T[lang];
  if (!t) throw new Error('ALL_T no tiene ' + lang);
  const DESTINOS = readVar(src, 'DESTINOS');
  const REVIEWS = readVar(src, 'REVIEWS');
  const TOUR_PAGES = readVar(src, 'TOUR_PAGES');
  const WA = readVar(src, 'WA_NUMBER');
  const EMAIL = readVar(src, 'EMAIL');
  const x = EXTRA[lang];
  const phoneShown = '+' + WA.slice(0, 2) + ' ' + WA.slice(2, 5) + ' ' + WA.slice(5, 8) + ' ' + WA.slice(8);

  const out = [];
  out.push(START);
  out.push('<div class="static-fallback" style="max-width:860px;margin:0 auto;padding:24px 20px;line-height:1.6">');
  out.push('<header><p><strong>Mayab Private Drivers</strong> — ' + esc(t.heroBadge) + '</p></header>');
  out.push('<nav><a href="#servicios">' + esc(t.navServices) + '</a> · <a href="#testimonios">' + esc(t.navTestimonios) + '</a> · <a href="#faq">' + esc(t.navFaq) + '</a> · <a href="' + esc((lang === 'en' ? '' : '/' + lang) + '/blog/') + '">' + esc(t.navBlog) + '</a></nav>');
  out.push('<main>');
  out.push('<h1>' + esc(t.heroTitle) + '</h1>');
  out.push('<p>' + esc(t.heroPara) + '</p>');
  out.push('<p>' + esc(x.languagesLine) + ' ' + esc(t.vehicleName) + ' · ' + esc(t.vehicleSub) + '.</p>');
  out.push('<ul><li>' + esc(t.vehicleBullet1) + '</li><li>' + esc(t.vehicleBullet2) + '</li><li>' + esc(t.vehicleBullet3) + '</li></ul>');

  out.push('<section id="servicios"><h2>' + esc(t.servicesTitle) + '</h2>');
  out.push('<p>' + esc(t.servicesSub) + '</p>');
  out.push('<h3>' + esc(t.svcTransferTitle) + '</h3><p>' + esc(t.svcTransferDesc) + '</p>');
  out.push('<h3>' + esc(t.svcTourTitle) + '</h3><p>' + esc(t.svcTourDesc) + '</p>');
  out.push('<p>' + esc(t.otherServicesText) + '</p></section>');

  out.push('<section id="destinos"><h2>' + esc(t.destinosTitle) + '</h2><ul>');
  DESTINOS.forEach(function (d) {
    if (TOUR_PAGES[d]) out.push('<li><a href="' + esc(TOUR_PAGES[d]) + '">' + esc(d) + '</a> (' + esc(x.tourPage) + ')</li>');
    else out.push('<li>' + esc(d) + '</li>');
  });
  out.push('</ul></section>');

  out.push('<section id="porque"><h2>' + esc(t.whyTitle) + '</h2><ul>');
  [1, 2, 3].forEach(function (n) {
    out.push('<li><strong>' + esc(t['why' + n + 'Title']) + ':</strong> ' + esc(t['why' + n + 'Desc']) + '</li>');
  });
  out.push('</ul></section>');

  out.push('<section id="testimonios"><h2>' + esc(t.testimoniosTitle) + '</h2>');
  out.push('<p>5.0 ' + esc(t.testimoniosRatingLabel.replace('{n}', String(REVIEWS.length))) + '</p>');
  REVIEWS.forEach(function (r) {
    const q = (lang === 'en' && r.quote_en) ? r.quote_en : r.quote;
    out.push('<blockquote><p>' + esc(q) + '</p><footer>— ' + esc(r.name) + '</footer></blockquote>');
  });
  out.push('</section>');

  out.push('<section id="faq"><h2>' + esc(t.faqTitle) + '</h2>');
  for (let n = 1; t['faq' + n + 'Q']; n++) {
    out.push('<h3>' + esc(t['faq' + n + 'Q']) + '</h3><p>' + esc(t['faq' + n + 'A']) + '</p>');
  }
  out.push('</section>');

  const BLOG_HOME = readVar(src, 'BLOG_HOME');
  const blogBase = (lang === 'en' ? '' : '/' + lang) + '/blog/';
  out.push('<section id="guias"><h2>' + esc(t.blogHomeTitle) + '</h2>');
  out.push('<p>' + esc(t.blogHomeSub) + '</p><ul>');
  BLOG_HOME.forEach(function (b) {
    out.push('<li><a href="' + esc(blogBase + b.slug + '/') + '">' + esc(t['blog' + b.n + 'Title']) + '</a>: ' + esc(t['blog' + b.n + 'Desc']) + '</li>');
  });
  out.push('</ul><p><a href="' + esc(blogBase) + '">' + esc(t.blogHomeAll) + '</a></p></section>');

  out.push('<section id="pagos"><h2>' + esc(t.pagoTitle) + '</h2><ul>');
  ['efectivoLabel', 'transferenciaLabel', 'tarjetaLabel', 'stripeLabel'].forEach(function (k) {
    if (t[k]) out.push('<li>' + esc(t[k]) + '</li>');
  });
  out.push('</ul></section>');

  out.push('<section id="contacto"><h2>' + esc(t.contactoTitle) + '</h2>');
  out.push('<p>' + esc(t.contactoZona) + '. ' + esc(t.contactoDisponibilidad) + '.</p>');
  out.push('<ul>');
  out.push('<li>' + esc(x.contact) + ': <a href="https://wa.me/' + esc(WA) + '">' + esc(phoneShown) + '</a></li>');
  out.push('<li>' + esc(x.email) + ': <a href="mailto:' + esc(EMAIL) + '">' + esc(EMAIL) + '</a></li>');
  out.push('<li><a href="/cotiza/">' + esc(x.quote) + '</a></li>');
  out.push('</ul>');
  out.push('<p>' + esc(t.contactoSmsNote) + '</p></section>');
  out.push('</main>');
  out.push('<footer><p>' + esc(t.footerText) + '</p></footer>');
  out.push('</div>');
  out.push(END);
  return out.join('\n');
}

let changed = 0;
for (const [lang, rel] of Object.entries(FILES)) {
  const file = path.join(ROOT, rel);
  const src = fs.readFileSync(file, 'utf8');
  const block = buildBlock(src, lang);
  let html;
  const s = src.indexOf(START.slice(0, 30));
  if (s !== -1) {
    const e = src.indexOf(END, s);
    if (e === -1) throw new Error('Bloque sin cierre en ' + rel);
    html = src.slice(0, s) + block + src.slice(e + END.length);
  } else {
    const needle = '<div id="app"></div>';
    if (src.split(needle).length !== 2) throw new Error('Esperaba un solo ' + needle + ' en ' + rel);
    html = src.replace(needle, '<div id="app">\n' + block + '\n</div>');
  }
  if (html !== src) { fs.writeFileSync(file, html); changed++; }
  console.log((html !== src ? 'actualizado ' : 'sin cambios ') + rel);
}
console.log(changed + ' archivo(s) modificados');
