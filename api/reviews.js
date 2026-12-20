// Public reviews API for mayabprivatedrivers.com.
//
// GET  -> returns { reviews: [...] }, newest first. No moderation: whatever
//         is POSTed (and passes basic validation) shows up immediately, the
//         same way Google Maps reviews have no pre-publication filter.
// POST -> appends one review { name, rating, comment, lang } to the shared
//         JSON file kept in Vercel Blob storage.
//
// Storage: a single JSON blob (reviews.json) is the whole "database". Good
// enough for a small local-business review volume; no server to maintain.
const { put, list } = require('@vercel/blob');

const PATHNAME = 'reviews.json';
const MAX_NAME = 80;
const MAX_COMMENT = 700;
const MAX_REVIEWS_KEPT = 1000;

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

function clean(reviews) {
  return reviews
    .filter((r) => r && typeof r === 'object')
    .map((r) => ({
      name: String(r.name || '').slice(0, MAX_NAME),
      rating: Math.min(5, Math.max(1, parseInt(r.rating, 10) || 5)),
      comment: String(r.comment || '').slice(0, MAX_COMMENT),
      lang: String(r.lang || 'es').slice(0, 2),
      createdAt: r.createdAt || new Date().toISOString(),
    }));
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
        name,
        rating,
        comment,
        lang,
        createdAt: new Date().toISOString(),
      });
      while (reviews.length > MAX_REVIEWS_KEPT) reviews.shift();

      await put(PATHNAME, JSON.stringify(reviews), {
        access: 'public',
        addRandomSuffix: false,
        allowOverwrite: true,
        contentType: 'application/json',
      });

      res.status(201).json({ ok: true });
    } catch (e) {
      res.status(500).json({ error: 'server_error' });
    }
    return;
  }

  res.setHeader('Allow', 'GET, POST');
  res.status(405).json({ error: 'method_not_allowed' });
};
