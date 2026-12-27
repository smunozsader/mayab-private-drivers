#!/usr/bin/env node
/**
 * Genera /es/index.html, /fr/index.html y /it/index.html a partir del
 * index.html raíz (la versión en INGLÉS, fuente única de verdad desde el
 * 26-nov-2026, cuando el inglés se movió a la raíz y el español a /es/).
 *
 * Por qué existe: el sitio es un single-page app (un solo <script> con el
 * objeto ALL_T y una función render()) que antes solo cambiaba de idioma
 * client-side, sin URLs propias. Los buscadores (y las vistas previas de
 * WhatsApp/Facebook, que casi nunca ejecutan JS) solo veían un único idioma.
 * Este script no duplica la lógica de render(): copia el archivo completo
 * (HTML + CSS + el mismo <script>) y solo cambia, por idioma, las etiquetas
 * de <head> que importan para SEO/compartir (title, description, og/twitter,
 * canonical, hreflang, og:locale, ld+json) y el idioma inicial (`state.lang`)
 * con el que arranca la app.
 *
 * Uso: después de editar el index.html raíz (ALL_T, BLOG_HOME, precios, lo
 * que sea), correr `node scripts/generate-lang-pages.js` desde la raíz del
 * repo y commitear index.html junto con es/index.html, fr/index.html e
 * it/index.html. Si no se corre este script después de un cambio en el
 * índice raíz, las 3 copias quedan desactualizadas (se detecta fácil: el
 * <script> de cada home debe ser idéntico al de la raíz salvo la línea
 * `lang: "xx",`).
 *
 * Nota histórica: antes del 26-nov-2026 la raíz era la versión en español y
 * este script generaba /en/, /fr/ e /it/. Tras mover el inglés a la raíz
 * (con el redirect 301 /en/ → / en vercel.json), se invirtió: ahora genera
 * /es/, /fr/ e /it/ a partir de la raíz en inglés.
 *
 * ⚠️  ADVERTENCIA (dic-2026), LEER ANTES DE CORRER ESTE SCRIPT EN LOS 3
 * ARCHIVOS REALES: cada home tiene, fuera del <script> de ALL_T, dos bloques
 * que SÍ están traducidos por idioma y que este script NO toca ni regenera:
 *   1. El <script type="application/ld+json"> de LocalBusiness con los
 *      "review" (reviewBody traducido por idioma) y el FAQPage.
 *   2. El bloque <!-- static-fallback:start/end --> (lo regenera
 *      scripts/build-static-fallback.js leyendo el ALL_T propio de cada
 *      archivo, así que sí queda correcto si se corre después).
 * Como este script copia el index.html raíz completo y solo reemplaza las
 * etiquetas de <head> ya listadas arriba, si lo corres contra es/fr/it
 * reales vas a PISAR el bloque ld+json de reviews/FAQ ya traducido (quedaría
 * en inglés) sin ninguna forma automática de recuperarlo. Antes de usarlo
 * para publicar, hay que extenderlo para que also localice ese bloque (o
 * verificar a mano después de correrlo que las reviews y el FAQ sigan en el
 * idioma correcto). Hasta entonces, para agregar/editar contenido que vive
 * solo en BLOG_HOME o en ALL_T (como un post nuevo del blog), es más seguro
 * copiar el <script> completo de la raíz a los otros 3 archivos a mano
 * (son idénticos salvo la línea `lang: "xx",`) en vez de correr este script.
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const SOURCE = path.join(ROOT, 'index.html');

const LANGS = {
  es: {
    htmlLang: 'es',
    title: 'Mayab Private Drivers — Transfers Aeropuerto y Day Tours en Mérida',
    description: 'Chofer privado bilingüe (inglés-español) en Mérida, Yucatán. Transfers de aeropuerto y day tours por la Península, tarifa fija. Cotiza por WhatsApp, SMS o correo.',
    ogLocale: 'es_MX',
    path: '/es/',
  },
  fr: {
    htmlLang: 'fr',
    title: 'Mayab Private Drivers — Transferts aéroport et excursions à Mérida',
    description: "Chauffeur privé bilingue (anglais-espagnol) à Mérida, Yucatán. Transferts aéroport et excursions à la journée, tarif fixe. Devis par WhatsApp, SMS ou e-mail.",
    ogLocale: 'fr_FR',
    path: '/fr/',
  },
  it: {
    htmlLang: 'it',
    title: 'Mayab Private Drivers — Transfer aeroportuali e tour a Mérida',
    description: 'Autista privato bilingue (inglese-spagnolo) a Mérida, Yucatán. Transfer aeroportuali e tour di un giorno, tariffa fissa. Preventivo su WhatsApp, SMS o email.',
    ogLocale: 'it_IT',
    path: '/it/',
  },
};
const ALL_LOCALES = ['es_MX', 'en_US', 'fr_FR', 'it_IT'];

const EN_TITLE = 'Mayab Private Drivers — Airport Transfers & Day Tours in Mérida';
const EN_DESCRIPTION = 'Bilingual (English-Spanish) private driver in Mérida, Yucatán. Flat-rate airport transfers and day tours across the Peninsula. Quote by WhatsApp, SMS, or email.';

function must(content, needle, label) {
  const count = content.split(needle).length - 1;
  if (count !== 1) {
    throw new Error(`Esperaba exactamente 1 ocurrencia de [${label}], encontré ${count}. Revisa el index.html raíz o este script.`);
  }
}

function buildPage(source, code, cfg) {
  let html = source;

  must(html, '<html lang="en">', 'html lang');
  html = html.replace('<html lang="en">', `<html lang="${cfg.htmlLang}">`);

  must(html, `<title>${EN_TITLE}</title>`, 'title');
  html = html.replace(`<title>${EN_TITLE}</title>`, `<title>${cfg.title}</title>`);

  must(html, `<meta name="description" content="${EN_DESCRIPTION}">`, 'meta description');
  html = html.replace(
    `<meta name="description" content="${EN_DESCRIPTION}">`,
    `<meta name="description" content="${cfg.description}">`
  );

  must(html, 'href="https://mayabprivatedrivers.com/">\n<link rel="alternate" hreflang="es"', 'canonical');
  html = html.replace(
    'href="https://mayabprivatedrivers.com/">\n<link rel="alternate" hreflang="es"',
    `href="https://mayabprivatedrivers.com${cfg.path}">\n<link rel="alternate" hreflang="es"`
  );

  must(html, `<meta property="og:title" content="${EN_TITLE}">`, 'og:title');
  html = html.replace(`<meta property="og:title" content="${EN_TITLE}">`, `<meta property="og:title" content="${cfg.title}">`);

  must(html, `<meta property="og:description" content="${EN_DESCRIPTION}">`, 'og:description');
  html = html.replace(
    `<meta property="og:description" content="${EN_DESCRIPTION}">`,
    `<meta property="og:description" content="${cfg.description}">`
  );

  must(html, '<meta property="og:url" content="https://mayabprivatedrivers.com/">', 'og:url');
  html = html.replace(
    '<meta property="og:url" content="https://mayabprivatedrivers.com/">',
    `<meta property="og:url" content="https://mayabprivatedrivers.com${cfg.path}">`
  );

  must(html, '<meta property="og:locale" content="en_US">', 'og:locale');
  const alternates = ALL_LOCALES.filter((l) => l !== cfg.ogLocale)
    .map((l) => `<meta property="og:locale:alternate" content="${l}">`)
    .join('\n');
  must(html, '<meta property="og:locale:alternate" content="es_MX">\n<meta property="og:locale:alternate" content="fr_FR">\n<meta property="og:locale:alternate" content="it_IT">', 'og:locale:alternate block');
  html = html.replace('<meta property="og:locale" content="en_US">', `<meta property="og:locale" content="${cfg.ogLocale}">`);
  html = html.replace(
    '<meta property="og:locale:alternate" content="es_MX">\n<meta property="og:locale:alternate" content="fr_FR">\n<meta property="og:locale:alternate" content="it_IT">',
    alternates
  );

  must(html, `<meta name="twitter:title" content="${EN_TITLE}">`, 'twitter:title');
  html = html.replace(`<meta name="twitter:title" content="${EN_TITLE}">`, `<meta name="twitter:title" content="${cfg.title}">`);

  must(html, `<meta name="twitter:description" content="${EN_DESCRIPTION}">`, 'twitter:description');
  html = html.replace(
    `<meta name="twitter:description" content="${EN_DESCRIPTION}">`,
    `<meta name="twitter:description" content="${cfg.description}">`
  );

  must(html, `"url": "https://mayabprivatedrivers.com/",`, 'ld+json url');
  html = html.replace(`"url": "https://mayabprivatedrivers.com/",`, `"url": "https://mayabprivatedrivers.com${cfg.path}",`);

  must(html, `"description": "${EN_DESCRIPTION}"`, 'ld+json description');
  html = html.replace(`"description": "${EN_DESCRIPTION}"`, `"description": "${cfg.description}"`);

  must(html, 'var state = {\n    lang: "en",', 'state.lang inicial');
  html = html.replace('var state = {\n    lang: "en",', `var state = {\n    lang: "${code}",`);

  return html;
}

const source = fs.readFileSync(SOURCE, 'utf8');

for (const [code, cfg] of Object.entries(LANGS)) {
  const page = buildPage(source, code, cfg);
  const dir = path.join(ROOT, code);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'index.html'), page, 'utf8');
  console.log(`✓ generado ${code}/index.html (${(page.length / 1024).toFixed(1)} KB)`);
}
