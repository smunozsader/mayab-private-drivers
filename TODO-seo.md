# SEO / sitio — lista de pendientes

Última actualización: 26-dic-2026

## Hecho en esta sesión

- [x] Confirmar que existe versión en inglés: el inglés vive en la **raíz** del sitio desde el 26-nov-2026 (`/`); español en `/es/`, francés en `/fr/`, italiano en `/it/`. `vercel.json` redirige `/en` y `/en/` → `/` (301).
- [x] Nuevo post de blog **"We Cater to Expats"** (`/blog/we-cater-to-expats/`), en los 4 idiomas, citando una fuente (Posta) sobre el tamaño de la comunidad de expats en Mérida.
- [x] Post enlazado desde el home (sección "Guides for expats and visitors" / BLOG_HOME) en los 4 idiomas, y desde el fallback estático sin JS.
- [x] `sitemap.xml` actualizado con las 4 URLs del nuevo post (con hreflang alternates).
- [x] `llms.txt` actualizado con el nuevo post.
- [x] `scripts/generate-lang-pages.js` corregido: estaba desactualizado desde la migración del 26-nov (asumía que la raíz era español); ahora asume correctamente que la raíz es inglés. **Ojo:** no toca el bloque ld+json de reviews/FAQ (ya traducido a mano por idioma) ni el fallback estático — ver advertencia dentro del propio script antes de correrlo contra los archivos reales.

## Pendiente — requiere que tú lo hagas (no lo puedo hacer yo)

- [ ] **Google Search Console:** sigue pendiente el motivo "Página con redirección" reportado el 9-dic-2026 (probablemente las URLs viejas `/en/` tras la migración — es el comportamiento esperado). Falta: entrar a Search Console, confirmar que son esas URLs, reenviar el sitemap actualizado y pedir reindexación de `/` y `/es/` con la herramienta de Inspección de URL.
- [ ] Verificar en Search Console que las 4 URLs nuevas del post "We Cater to Expats" se indexen sin problema.
- [ ] (Opcional) Dar de alta el sitio también en **Bing Webmaster Tools** — Bing/Copilot y algunos buscadores de IA lo usan, y es gratis.

## Ideas para mejorar el SEO (no urgentes, para cuando haya tiempo)

- [ ] El bloque ld+json de `LocalBusiness` (reviews + FAQPage) está traducido a mano por idioma y **no lo regenera ningún script** — si cambias una reseña o una pregunta del FAQ, hay que editar los 4 archivos (`index.html`, `es/`, `fr/`, `it/`) a mano y con cuidado.
- [ ] Las páginas de inicio (`/`, `/es/`, `/fr/`, `/it/`) no tienen `<lastmod>` en el sitemap (las de tours y blog sí). No es un error, pero añadirlo ayuda a que Google note cuándo cambió el home.
- [ ] Nada de HTTP/sitio apunta todavía a una cuenta de **Bing Webmaster Tools** (solo hay verificación de Google). Opcional, pero gratis y rápido.
- [ ] El texto "Prices checked" (`updated` en `UI`) en los posts de blog se reutiliza para el nuevo post, que no trata de precios — es un detalle menor de copy, se puede ajustar a algo como "Reviewed" si quieres más adelante.
- [ ] Considerar un 4° post de blog más adelante (ej. sobre importar/comprar coche, o sobre notarías/fideicomiso para extranjeros) — mismo patrón que `scripts/build-blog.py`.

## Cómo seguir el patrón para el próximo cambio

1. Editar `scripts/build-blog.py` (agregar un post a `POSTS`) y correr `python3 scripts/build-blog.py`.
2. Si el post se va a enlazar desde el home: agregar `blogN...` a `ALL_T` y la entrada a `BLOG_HOME` en `index.html`, y copiar el mismo bloque `<script>` a `es/`, `fr/`, `it/index.html` (son idénticos salvo `lang: "xx",`).
3. Correr `node scripts/build-static-fallback.js`.
4. Agregar las 4 URLs nuevas a `sitemap.xml` y a `llms.txt`.
