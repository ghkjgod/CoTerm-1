"use strict";

const http = require("node:http");
const crypto = require("node:crypto");
const { Firestore } = require("@google-cloud/firestore");

const PORT = Number(process.env.PORT || 8080);
const COLLECTION = process.env.FIRESTORE_COLLECTION || "coterm1_waitlist";
const ADMIN_TOKEN = process.env.ADMIN_EXPORT_TOKEN || "";
const ALLOWED_ORIGINS = (
  process.env.ALLOWED_ORIGINS ||
  "https://ghkjgod.github.io,http://localhost:8080,http://127.0.0.1:8080"
)
  .split(",")
  .map((s) => s.trim())
  .filter(Boolean);

const ALLOWED_SKUS = new Set(["standard", "4g-addon", "dev-kit", "undecided"]);
const EMAIL_RE = /^[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,189}\.[a-z]{2,24}$/i;
const RATE_WINDOW_MS = 10 * 60 * 1000;
const RATE_MAX_REQ = 12;
const ipHits = new Map();

const db = new Firestore();

function isAllowedOrigin(origin) {
  if (!origin) return true;
  if (ALLOWED_ORIGINS.includes(origin)) return true;
  // Allow Google Firebase Hosting default domains for this GCP project
  if (/^https:\/\/[a-z0-9-]+\.(web\.app|firebaseapp\.com)$/i.test(origin)) {
    return true;
  }
  return false;
}

function setCors(req, res) {
  const origin = req.headers.origin || "";
  if (origin && isAllowedOrigin(origin)) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Vary", "Origin");
  }
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Cache-Control", "no-store");
}

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8" });
  res.end(body);
}

function getClientIp(req) {
  const xff = req.headers["x-forwarded-for"];
  if (typeof xff === "string" && xff.trim()) {
    return xff.split(",")[0].trim();
  }
  return req.socket.remoteAddress || "unknown";
}

function checkRateLimit(ip) {
  const now = Date.now();
  const list = (ipHits.get(ip) || []).filter((t) => now - t < RATE_WINDOW_MS);
  if (list.length >= RATE_MAX_REQ) {
    ipHits.set(ip, list);
    return false;
  }
  list.push(now);
  ipHits.set(ip, list);
  if (ipHits.size > 4096) {
    for (const [key, times] of ipHits) {
      if (!times.some((t) => now - t < RATE_WINDOW_MS)) ipHits.delete(key);
    }
  }
  return true;
}

function readJsonBody(req, maxBytes = 4096) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > maxBytes) {
        reject(new Error("BODY_TOO_LARGE"));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf8");
        resolve(raw ? JSON.parse(raw) : {});
      } catch {
        reject(new Error("INVALID_JSON"));
      }
    });
    req.on("error", reject);
  });
}

function validAdminAuth(req) {
  if (!ADMIN_TOKEN || ADMIN_TOKEN.length < 16) return false;
  const auth = req.headers.authorization || "";
  if (!auth.startsWith("Bearer ")) return false;
  const provided = Buffer.from(auth.slice(7));
  const expected = Buffer.from(ADMIN_TOKEN);
  if (provided.length !== expected.length) return false;
  return crypto.timingSafeEqual(provided, expected);
}

function csvEscape(value) {
  const s = String(value ?? "").replace(/\r?\n/g, " ");
  // Guard against spreadsheet formula injection on exported CSV
  const safe = /^[=+\-@]/.test(s) ? "'" + s : s;
  return `"${safe.replace(/"/g, '""')}"`;
}

async function handleSubscribe(req, res) {
  const origin = req.headers.origin || "";
  if (origin && !isAllowedOrigin(origin)) {
    return sendJson(res, 403, { ok: false, error: "Origin not allowed" });
  }
  const ip = getClientIp(req);
  if (!checkRateLimit(ip)) {
    return sendJson(res, 429, { ok: false, error: "Too many requests, please retry later." });
  }

  let data;
  try {
    data = await readJsonBody(req);
  } catch (err) {
    return sendJson(res, 400, { ok: false, error: err.message === "BODY_TOO_LARGE" ? "Payload too large" : "Invalid JSON" });
  }

  // Silent accept for hidden honeypot field filled by spam bots
  if (typeof data.website === "string" && data.website.trim().length > 0) {
    return sendJson(res, 200, { ok: true, status: "subscribed" });
  }

  const email = typeof data.email === "string" ? data.email.trim().toLowerCase() : "";
  if (!email || email.length > 254 || !EMAIL_RE.test(email)) {
    return sendJson(res, 400, { ok: false, error: "Please enter a valid email address." });
  }

  const sku = ALLOWED_SKUS.has(data.sku) ? data.sku : "standard";
  const source =
    typeof data.source === "string"
      ? data.source.trim().slice(0, 64).replace(/[^a-zA-Z0-9._:/-]/g, "")
      : "direct";

  const docId = crypto.createHash("sha256").update(email).digest("hex").slice(0, 32);
  const ipHash = crypto.createHash("sha256").update(ip).digest("hex").slice(0, 16);
  const nowIso = new Date().toISOString();

  const ref = db.collection(COLLECTION).doc(docId);
  const snap = await ref.get();
  if (snap.exists) {
    await ref.set(
      { sku, last_source: source, updated_at: nowIso },
      { merge: true }
    );
    return sendJson(res, 200, {
      ok: true,
      status: "already_subscribed",
      message: "You're already on the CoTerm-1 launch list — we'll notify you as soon as Crowd Supply goes live!"
    });
  }

  await ref.set({
    email,
    sku,
    source,
    ip_hash: ipHash,
    created_at: nowIso,
    updated_at: nowIso
  });

  return sendJson(res, 201, {
    ok: true,
    status: "subscribed",
    message: "You're on the list! We'll email you once CoTerm-1 launches on Crowd Supply."
  });
}

async function handleExportCsv(req, res) {
  if (!validAdminAuth(req)) {
    return sendJson(res, 401, { ok: false, error: "Unauthorized" });
  }
  const snap = await db.collection(COLLECTION).orderBy("created_at", "desc").get();
  const lines = ["email,sku,source,created_at"];
  snap.forEach((doc) => {
    const d = doc.data();
    lines.push(
      [d.email, d.sku, d.source, d.created_at].map(csvEscape).join(",")
    );
  });
  res.writeHead(200, {
    "Content-Type": "text/csv; charset=utf-8",
    "Content-Disposition": 'attachment; filename="coterm1-waitlist.csv"'
  });
  res.end(lines.join("\n") + "\n");
}

const server = http.createServer(async (req, res) => {
  setCors(req, res);
  const url = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);

  if (req.method === "OPTIONS") {
    res.writeHead(204);
    return res.end();
  }

  try {
    if (req.method === "GET" && (url.pathname === "/api/health" || url.pathname === "/")) {
      return sendJson(res, 200, { ok: true, service: "coterm-1-waitlist" });
    }
    if (req.method === "POST" && url.pathname === "/api/subscribe") {
      return await handleSubscribe(req, res);
    }
    if (req.method === "GET" && url.pathname === "/api/export.csv") {
      return await handleExportCsv(req, res);
    }
    return sendJson(res, 404, { ok: false, error: "Not found" });
  } catch (err) {
    console.error("Request error:", err && err.message ? err.message : err);
    return sendJson(res, 500, { ok: false, error: "Internal server error" });
  }
});

server.listen(PORT, () => {
  console.log(`CoTerm-1 waitlist API listening on :${PORT}`);
});
