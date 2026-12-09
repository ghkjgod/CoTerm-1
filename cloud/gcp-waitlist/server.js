"use strict";

const http = require("node:http");
const crypto = require("node:crypto");
const { Firestore } = require("@google-cloud/firestore");

const PORT = Number(process.env.PORT || 8080);
const COLLECTION = process.env.FIRESTORE_COLLECTION || "coterm1_waitlist";
const ADMIN_TOKEN = process.env.ADMIN_EXPORT_TOKEN || "";
const GCP_PROJECT = process.env.GCP_PROJECT || process.env.GOOGLE_CLOUD_PROJECT || "";
const GCP_REGION = process.env.GCP_REGION || "us-central1";
const VERTEX_MODEL = process.env.VERTEX_MODEL || "gemini-3-flash-preview";
const VERTEX_LOCATION = process.env.VERTEX_LOCATION || "global";
const VERTEX_THINKING_LEVEL = process.env.VERTEX_THINKING_LEVEL || "MINIMAL";
const VERTEX_FALLBACK_MODEL = process.env.VERTEX_FALLBACK_MODEL || "gemini-2.5-flash";
const VERTEX_FALLBACK_LOCATION = process.env.VERTEX_FALLBACK_LOCATION || "global";
const DAILY_DEMO_CAP = Number(process.env.DAILY_DEMO_CAP || 1500);
const ALLOWED_ORIGINS = (
  process.env.ALLOWED_ORIGINS ||
  "https://ghkjgod.github.io,http://localhost:8080,http://127.0.0.1:8080"
)
  .split(",")
  .map((s) => s.trim())
  .filter(Boolean);

const ALLOWED_SKUS = new Set(["standard", "4g-addon", "dev-kit", "undecided"]);
const EMAIL_RE = /^[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,189}\.[a-z]{2,24}$/i;
const SUB_WINDOW_MS = 10 * 60 * 1000;
const SUB_MAX_REQ = 12;
const DEMO_WINDOW_MS = 60 * 60 * 1000;
const DEMO_MAX_REQ = 25;

const subHits = new Map();
const demoHits = new Map();
let dailyDay = "";
let dailyDemoCount = 0;
let cachedToken = { token: "", expiresAt: 0 };

const db = new Firestore();

function isAllowedOrigin(origin) {
  if (!origin) return true;
  if (ALLOWED_ORIGINS.includes(origin)) return true;
  if (/^https:\/\/[a-z0-9-]+\.(web\.app|firebaseapp\.com|a\.run\.app)$/i.test(origin)) {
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

function checkRateLimit(map, ip, windowMs, maxReq) {
  const now = Date.now();
  const list = (map.get(ip) || []).filter((t) => now - t < windowMs);
  if (list.length >= maxReq) {
    map.set(ip, list);
    return false;
  }
  list.push(now);
  map.set(ip, list);
  if (map.size > 4096) {
    for (const [key, times] of map) {
      if (!times.some((t) => now - t < windowMs)) map.delete(key);
    }
  }
  return true;
}

function readJsonBody(req, maxBytes = 8192) {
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
  const safe = /^[=+\-@]/.test(s) ? "'" + s : s;
  return `"${safe.replace(/"/g, '""')}"`;
}

async function handleSubscribe(req, res) {
  const origin = req.headers.origin || "";
  if (origin && !isAllowedOrigin(origin)) {
    return sendJson(res, 403, { ok: false, error: "Origin not allowed" });
  }
  const ip = getClientIp(req);
  if (!checkRateLimit(subHits, ip, SUB_WINDOW_MS, SUB_MAX_REQ)) {
    return sendJson(res, 429, { ok: false, error: "Too many requests, please retry later." });
  }

  let data;
  try {
    data = await readJsonBody(req, 4096);
  } catch (err) {
    return sendJson(res, 400, {
      ok: false,
      error: err.message === "BODY_TOO_LARGE" ? "Payload too large" : "Invalid JSON"
    });
  }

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
    await ref.set({ sku, last_source: source, updated_at: nowIso }, { merge: true });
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
    lines.push([d.email, d.sku, d.source, d.created_at].map(csvEscape).join(","));
  });
  res.writeHead(200, {
    "Content-Type": "text/csv; charset=utf-8",
    "Content-Disposition": 'attachment; filename="coterm1-waitlist.csv"'
  });
  res.end(lines.join("\n") + "\n");
}

// Fetch GCP Metadata Server OAuth2 token on Cloud Run (zero stored API keys!)
async function getMetadataAccessToken() {
  const now = Date.now();
  if (cachedToken.token && now < cachedToken.expiresAt - 60000) {
    return cachedToken.token;
  }
  const resp = await fetch(
    "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token",
    { headers: { "Metadata-Flavor": "Google" }, signal: AbortSignal.timeout(2500) }
  );
  if (!resp.ok) throw new Error(`metadata_token_${resp.status}`);
  const body = await resp.json();
  cachedToken = {
    token: body.access_token,
    expiresAt: now + Number(body.expires_in || 3000) * 1000
  };
  return cachedToken.token;
}

// Whitelisted sandbox commands so the demo stays 100% realistic and safe
const SANDBOX_COMMANDS = [
  "nginx -t",
  "sudo systemctl restart nginx",
  "systemctl status nginx",
  "journalctl -u nginx -n 10",
  "df -h",
  "free -m",
  "ss -tlnp",
  "uptime",
  "dmesg | tail -n 8",
  "ping -c 3 10.0.4.1",
  "cat /etc/nginx/sites-enabled/default"
];

function deterministicFallback(question, context, privMode) {
  const q = `${question} ${privMode ? "" : context}`.toLowerCase();
  if (privMode) {
    return {
      explanation:
        "Private mode (/private) is active: terminal output is hidden from the model and command approval is paused. Switch back to /context to let AI inspect your terminal.",
      suggested_command: ""
    };
  }
  if (/nginx|502|upstream|bad gateway|syntax|fail|挂|错|修/.test(q)) {
    if (/syntax is ok|test is successful/.test(context.toLowerCase())) {
      return {
        explanation: "Nginx config syntax is now valid. Restart nginx to bring the upstream proxy back online.",
        suggested_command: "sudo systemctl restart nginx"
      };
    }
    if (/active \(running\)/.test(context.toLowerCase())) {
      return {
        explanation: "nginx.service is active (running) and listening on :80/:443. You can check listening sockets next.",
        suggested_command: "ss -tlnp"
      };
    }
    return {
      explanation:
        "Terminal shows nginx.service failed with a config directive error on line 18. Validate the patched configuration first before restarting.",
      suggested_command: "nginx -t"
    };
  }
  if (/disk|storage|df|磁盘|空间/.test(q)) {
    return {
      explanation: "Check mounted filesystem utilization on prod-web-01 to verify /var/log isn't full.",
      suggested_command: "df -h"
    };
  }
  if (/mem|ram|oom|内存/.test(q)) {
    return {
      explanation: "Inspect available RAM and swap usage to rule out memory pressure.",
      suggested_command: "free -m"
    };
  }
  if (/ping|net|eth|rj45|网络|网关/.test(q)) {
    return {
      explanation: "Run a quick 3-packet ICMP check against the rack gateway over the wired link.",
      suggested_command: "ping -c 3 10.0.4.1"
    };
  }
  if (/port|listen|socket|端口/.test(q)) {
    return {
      explanation: "List listening TCP sockets to confirm which daemons are bound.",
      suggested_command: "ss -tlnp"
    };
  }
  return {
    explanation:
      "I can inspect nginx logs, disk, memory, or network links on prod-web-01. Let's check current nginx status first.",
    suggested_command: "systemctl status nginx"
  };
}

async function invokeVertexModel(token, model, location, thinkingConfig, systemPrompt, userPayload) {
  const host = location === "global" ? "aiplatform.googleapis.com" : `${location}-aiplatform.googleapis.com`;
  const endpoint = `https://${host}/v1/projects/${encodeURIComponent(
    GCP_PROJECT
  )}/locations/${encodeURIComponent(location)}/publishers/google/models/${encodeURIComponent(
    model
  )}:generateContent`;

  const genConfig = {
    temperature: 0.2,
    maxOutputTokens: 1024,
    responseMimeType: "application/json",
    responseSchema: {
      type: "OBJECT",
      properties: {
        explanation: { type: "STRING" },
        suggested_command: { type: "STRING" }
      },
      required: ["explanation", "suggested_command"]
    }
  };
  if (thinkingConfig) genConfig.thinkingConfig = thinkingConfig;

  const resp = await fetch(endpoint, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: systemPrompt }] },
      contents: [{ role: "user", parts: [{ text: userPayload }] }],
      generationConfig: genConfig
    }),
    signal: AbortSignal.timeout(14000)
  });

  if (!resp.ok) {
    const errText = await resp.text().catch(() => "");
    throw new Error(`vertex_${model}_${resp.status}:${errText.slice(0, 140)}`);
  }
  const body = await resp.json();
  const parts = body?.candidates?.[0]?.content?.parts || [];
  const rawText = parts
    .filter((p) => !p.thought && typeof p.text === "string")
    .map((p) => p.text)
    .join("");
  const parsed = JSON.parse(rawText);
  const explanation = String(parsed.explanation || "").trim().slice(0, 360);
  if (!explanation) throw new Error("EMPTY_EXPLANATION");
  return { explanation, suggested_command: String(parsed.suggested_command || "").trim(), model };
}

async function callVertexDemo(question, context, privMode) {
  if (!GCP_PROJECT) throw new Error("NO_GCP_PROJECT");
  const today = new Date().toISOString().slice(0, 10);
  if (dailyDay !== today) {
    dailyDay = today;
    dailyDemoCount = 0;
  }
  if (dailyDemoCount >= DAILY_DEMO_CAP) {
    throw new Error("DAILY_CAP_REACHED");
  }
  dailyDemoCount++;

  const token = await getMetadataAccessToken();
  const systemPrompt = [
    "You are CoTerm-1's embedded pocket Linux sysadmin AI assistant inside a live web simulator for prod-web-01.",
    "Respond concisely in 1-2 short sentences (under 220 characters) matching the user's language (English or Chinese).",
    "Return strict JSON with keys: explanation (string) and suggested_command (string, empty if no command needed or if private_mode is true).",
    "When suggesting a command, ONLY pick ONE command from this exact sandbox allowlist:",
    SANDBOX_COMMANDS.join(" | "),
    "If private_mode is true, note that terminal context is hidden and set suggested_command to empty string."
  ].join("\n");

  const userPayload = JSON.stringify({
    private_mode: Boolean(privMode),
    terminal_tail: privMode ? "(hidden by /private)" : context.slice(-1400),
    question: question.slice(0, 300)
  });

  const primaryThinking = VERTEX_MODEL.startsWith("gemini-3")
    ? { thinkingLevel: VERTEX_THINKING_LEVEL }
    : { thinkingBudget: 128 };

  let out;
  try {
    out = await invokeVertexModel(token, VERTEX_MODEL, VERTEX_LOCATION, primaryThinking, systemPrompt, userPayload);
  } catch (primaryErr) {
    if (!VERTEX_FALLBACK_MODEL || VERTEX_FALLBACK_MODEL === VERTEX_MODEL) throw primaryErr;
    console.warn("Primary Vertex model fallback:", primaryErr && primaryErr.message ? primaryErr.message : primaryErr);
    out = await invokeVertexModel(
      token,
      VERTEX_FALLBACK_MODEL,
      VERTEX_FALLBACK_LOCATION,
      { thinkingBudget: 0 },
      systemPrompt,
      userPayload
    );
  }

  let cmd = out.suggested_command;
  if (privMode || !SANDBOX_COMMANDS.includes(cmd)) cmd = "";
  return { explanation: out.explanation, suggested_command: cmd, model: out.model };
}

async function handleDemoAi(req, res) {
  const origin = req.headers.origin || "";
  if (origin && !isAllowedOrigin(origin)) {
    return sendJson(res, 403, { ok: false, error: "Origin not allowed" });
  }
  const ip = getClientIp(req);
  if (!checkRateLimit(demoHits, ip, DEMO_WINDOW_MS, DEMO_MAX_REQ)) {
    return sendJson(res, 429, {
      ok: false,
      error: "Demo rate limit reached (25 queries/hour). Please try again shortly."
    });
  }

  let data;
  try {
    data = await readJsonBody(req, 6144);
  } catch (err) {
    return sendJson(res, 400, {
      ok: false,
      error: err.message === "BODY_TOO_LARGE" ? "Payload too large" : "Invalid JSON"
    });
  }

  const question = typeof data.question === "string" ? data.question.trim().slice(0, 300) : "";
  const context = typeof data.context === "string" ? data.context.slice(-1600) : "";
  const privMode = Boolean(data.private_mode);
  if (!question) {
    return sendJson(res, 400, { ok: false, error: "Question is required." });
  }

  try {
    const out = await callVertexDemo(question, context, privMode);
    return sendJson(res, 200, {
      ok: true,
      mode: "vertex-ai",
      model: out.model || VERTEX_MODEL,
      explanation: out.explanation,
      suggested_command: out.suggested_command
    });
  } catch (err) {
    console.warn("Vertex demo fallback:", err && err.message ? err.message : err);
    const fb = deterministicFallback(question, context, privMode);
    return sendJson(res, 200, {
      ok: true,
      mode: "sandbox-fallback",
      explanation: fb.explanation,
      suggested_command: fb.suggested_command
    });
  }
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
      return sendJson(res, 200, {
        ok: true,
        service: "coterm-1-waitlist",
        demo_ai_enabled: Boolean(GCP_PROJECT),
        model: VERTEX_MODEL
      });
    }
    if (req.method === "POST" && url.pathname === "/api/subscribe") {
      return await handleSubscribe(req, res);
    }
    if (req.method === "POST" && url.pathname === "/api/demo-ai") {
      return await handleDemoAi(req, res);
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
  console.log(`CoTerm-1 waitlist + demo API listening on :${PORT} (project=${GCP_PROJECT || "local"})`);
});
