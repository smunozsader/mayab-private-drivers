# Mayab Private Drivers

Landing page — bilingual (ES/EN/FR/IT) private driver service in Mérida, Yucatán.

Static site, no build step. Deploy as-is to Vercel (or any static host): the whole page is `index.html`.

## Contenido visible para buscadores de IA

La home pinta todo con JavaScript. Para que los rastreadores que no ejecutan JS
(ChatGPT, Claude, Perplexity, vistas previas) vean el texto, cada home lleva
dentro de `<div id="app">` un bloque en HTML plano generado a partir de `ALL_T`.
Después de editar textos de la home, correr `node scripts/build-static-fallback.js`.
`llms.txt` en la raíz resume el negocio y enlaza las páginas principales.

## Blog

Páginas estáticas en `/blog/` (y `/es/`, `/fr/`, `/it/`), generadas con
`python3 scripts/build-blog.py` a partir de `POSTS` dentro del script.
Al agregar un post, añadir sus URLs a `sitemap.xml` y a `llms.txt`.
