// Public reviews API for mayabprivatedrivers.com.
//
// GET  -> returns { reviews: [...] }, newest first. No moderation: whatever
//         is POSTed (and passes basic validation) shows up immediately, the
//         same way Google Maps reviews have no pre-publication filter.
// POST -> three actions, dispatched by body.action:
//   - "submit" (default, no action field needed) -> a visitor appends one
//     review { name, rating, comment, lang }.
//   - "reply"  -> the business owner replies to a review, like the
//     "Response from the owner" block under a Google review. Requires
//     adminToken to match REVIEWS_ADMIN_TOKEN.
//   - "delete" -> the owner removes a review entirely (spam/abuse).
//     Requires adminToken too.
//
// Storage: a single JSON blob (reviews.json) is the whole "database". Good
// enough for a small local-business review volume; no server to maintain.
const { put, list } = require('@vercel/blob');

const PATHNAME = 'reviews.json';
const MAX_NAME = 80;
const MAX_COMMENT = 700;
const MAX_REPLY = 700;
const MAX_REVIEWS_KEPT = 1000;

function genId() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
}

async function readReviews() {
  try {
    const { blobs } = await list({ prefix: PATHNAME, limit: 1 });
    const blob = blobs.find((b) => b.pathname === PATHNAME);
    if (!blob) return [];
    const res = await fetch(blob.url, { cache: 'no-store' });
    if (!res.ok) return [];
    const data = await res.json().catch(() => []);
    return Array.isArray(data) ? data : [];
  } catch (e) {
    return [];
  }
}

async function writeReviews(reviews) {
  await put(PATHNAME, JSON.stringify(reviews), {
    access: 'public',
    addRandomSuffix: false,
    allowOverwrite: true,
    contentType: 'application/json',
  });
}

function cleanReply(reply) {
  if (!reply || typeof reply !== 'object') return null;
  const text = String(reply.text || '').trim().slice(0, MAX_REPLY);
  if (!text) return null;
  return { text, createdAt: reply.createdAt || new Date().toISOString() };
}

function clean(reviews) {
  return reviews
    .filter((r) => r && typeof r === 'object')
    .map((r) => ({
      id: String(r.id || genId()),
      name: String(r.name || '').slice(0, MAX_NAME),
      rating: Math.min(5, Math.max(1, parseInt(r.rating, 10) || 5)),
      comment: String(r.comment || '').slice(0, MAX_COMMENT),
      lang: String(r.lang || 'es').slice(0, 2),
      createdAt: r.createdAt || new Date().toISOString(),
      reply: cleanReply(r.reply),
    }));
}

function isAdmin(req, body) {
  const expected = process.env.REVIEWS_ADMIN_TOKEN;
  if (!expected) return false; // feature disabled until the env var exists
  const header = req.headers.authorization || '';
  const bearer = header.startsWith('Bearer ') ? header.slice(7) : '';
  const token = bearer || (body && body.adminToken) || '';
  return token === expected;
}

module.exports = async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');

  if (req.method === 'GET') {
    const reviews = clean(await readReviews()).sort(
      (a, b) => new Date(b.createdAt) - new Date(a.createdAt)
    );
    res.status(200).json({ reviews });
    return;
  }

  if (req.method === 'POST') {
    try {
      const body =
        req.body && typeof req.body === 'object'
          ? req.body
          : JSON.parse(req.body || '{}');

      const action = body.action || 'submit';

      if (action === 'reply' || action === 'delete') {
        if (!isAdmin(req, body)) {
          res.status(401).json({ error: 'unauthorized' });
          return;
        }
        const id = String(body.id || '');
        const reviews = clean(await readReviews());
        const idx = reviews.findIndex((r) => r.id === id);
        if (idx === -1) {
          res.status(404).json({ error: 'not_found' });
          return;
        }

        if (action === 'delete') {
          reviews.splice(idx, 1);
        } else {
          const text = String(body.text || '').trim().slice(0, MAX_REPLY);
          if (!text) {
            reviews[idx].reply = null;
          } else {
            reviews[idx].reply = { text, createdAt: new Date().toISOString() };
          }
        }

        await writeReviews(reviews);
        res.status(200).json({ ok: true, reviews });
        return;
      }

      // action === 'submit' (public, no auth) -------------------------
      // Honeypot: a real visitor never fills this hidden field. Pretend
      // success so a bot doesn't learn to adapt, but drop the submission.
      if (body.website) {
        res.status(201).json({ ok: true });
        return;
      }

      const name = String(body.name || '').trim().slice(0, MAX_NAME);
      const comment = String(body.comment || '').trim().slice(0, MAX_COMMENT);
      const rating = Math.min(5, Math.max(1, parseInt(body.rating, 10) || 0));
      const lang = String(body.lang || 'es').slice(0, 2);

      if (!name || !comment || !rating) {
        res.status(400).json({ error: 'missing_fields' });
        return;
      }

      const reviews = await readReviews();
      reviews.push({
        id: genId(),
        name,
        rating,
        comment,
        lang,
        createdAt: new Date().toISOString(),
        reply: null,
      });
      while (reviews.length > MAX_REVIEWS_KEPT) reviews.shift();

      await writeReviews(reviews);

      res.status(201).json({ ok: true });
    } catch (e) {
      res.status(500).json({ error: 'server_error' });
    }
    return;
  }

  res.setHeader('Allow', 'GET, POST');
  res.status(405).json({ error: 'method_not_allowed' });
};
