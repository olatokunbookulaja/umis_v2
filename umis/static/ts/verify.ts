// umis/static/ts/verify.ts

/**
 * SignedResponse shape returned by the UMIS verification API.
 */
export type SignedResponse = {
  payload: any;
  signature: string; // hex HMAC-SHA256
  ts: string;        // unix seconds as string
};

/**
 * Options for verification.
 */
export type VerifyOptions = {
  /** Max allowed clock skew in seconds (default 300 = 5 minutes). */
  maxSkewSeconds?: number;
};

/* =========================
   Utilities
   ========================= */

/** Constant-time equality for Uint8Array. */
function constantTimeEqual(a: Uint8Array, b: Uint8Array): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

/** Convert hex string to Uint8Array. */
function hexToBytes(hex: string): Uint8Array {
  if (!/^[0-9a-fA-F]*$/.test(hex) || hex.length % 2 !== 0) return new Uint8Array([]);
  const out = new Uint8Array(hex.length / 2);
  for (let i = 0; i < out.length; i++) {
    out[i] = parseInt(hex.substr(i * 2, 2), 16);
  }
  return out;
}

/** Convert Uint8Array to hex string. */
function bytesToHex(bytes: Uint8Array): string {
  return Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
}

/**
 * Stable, recursive JSON stringify (canonical form).
 * - Sorts object keys lexicographically at every depth.
 * - Preserves arrays order.
 * - Converts `undefined` to `null` (to avoid dropping fields).
 */
function stableStringify(value: any): string {
  const seen = new WeakSet();

  const walk = (v: any): any => {
    if (v === undefined || Number.isNaN(v)) return null;
    if (v === null || typeof v === "number" || typeof v === "boolean" || typeof v === "string") return v;
    if (v instanceof Date) return v.toISOString();

    if (Array.isArray(v)) return v.map(walk);

    if (typeof v === "object") {
      if (seen.has(v)) throw new TypeError("Cannot stringify circular structure");
      seen.add(v);
      const keys = Object.keys(v).sort();
      const out: Record<string, any> = {};
      for (const k of keys) out[k] = walk(v[k]);
      seen.delete(v);
      return out;
    }

    // Fallback: stringify unknown types via toString()
    return String(v);
  };

  return JSON.stringify(walk(value));
}

/* =========================
   HMAC-SHA256 (Web Crypto / Node)
   ========================= */

/** Feature detect Web Crypto subtle API. */
const hasWebCrypto = typeof globalThis !== "undefined"
  && typeof (globalThis as any).crypto !== "undefined"
  && typeof (globalThis as any).crypto.subtle !== "undefined";

/** UTF-8 encoder (browser/Node). */
const te = new (globalThis as any).TextEncoder
  ? new TextEncoder()
  : { encode: (s: string) => Buffer.from(s, "utf8") };

/** Compute HMAC-SHA256 using Web Crypto if available, else Node. Returns raw bytes. */
async function hmacSha256(keyUtf8: string, messageUtf8: string): Promise<Uint8Array> {
  if (hasWebCrypto) {
    const keyData = te.encode(keyUtf8);
    const msgData = te.encode(messageUtf8);
    const cryptoKey = await crypto.subtle.importKey(
      "raw",
      keyData,
      { name: "HMAC", hash: "SHA-256" },
      false,
      ["sign"]
    );
    const sig = await crypto.subtle.sign("HMAC", cryptoKey, msgData);
    return new Uint8Array(sig);
  }

  // Node fallback (dynamic import to avoid bundling issues in the browser)
  const nodeCrypto = await import("crypto");
  const h = nodeCrypto.createHmac("sha256", Buffer.from(keyUtf8, "utf8"));
  h.update(messageUtf8, "utf8");
  return new Uint8Array(h.digest());
}

/** Node-only sync HMAC (for server scripts/tests). */
function hmacSha256SyncNode(keyUtf8: string, messageUtf8: string): Uint8Array {
  // eslint-disable-next-line @typescript-eslint/no-var-requires
  const nodeCrypto = require("crypto") as typeof import("crypto");
  const h = nodeCrypto.createHmac("sha256", Buffer.from(keyUtf8, "utf8"));
  h.update(messageUtf8, "utf8");
  return new Uint8Array(h.digest());
}

/* =========================
   Public API
   ========================= */

/**
 * Verify a SignedResponse using HMAC-SHA256 (async, works in browser & Node).
 *
 * @param res    The signed response from UMIS API.
 * @param secret Shared HMAC secret (VERIFY_API_SECRET).
 * @param opts   Optional settings (clock skew).
 * @returns      Promise<boolean> indicating integrity & freshness.
 */
export async function verifySignedResponse(
  res: SignedResponse,
  secret: string,
  opts: VerifyOptions = {}
): Promise<boolean> {
  try {
    if (!res || typeof res !== "object") return false;
    const { payload, signature, ts } = res as SignedResponse;
    if (!signature || !ts || typeof signature !== "string" || typeof ts !== "string") return false;

    // Timestamp skew
    const maxSkew = Number.isFinite(opts.maxSkewSeconds as number) ? (opts.maxSkewSeconds as number) : 300;
    const now = Math.floor(Date.now() / 1000);
    const tsNum = Number.parseInt(ts, 10);
    if (!Number.isFinite(tsNum) || Math.abs(now - tsNum) > maxSkew) return false;

    // Canonical message for HMAC
    const canonical = stableStringify(payload ?? {});
    const toSign = `${canonical}|${ts}`;

    // Compute HMAC and compare in constant time
    const mac = await hmacSha256(secret, toSign);
    const macHex = bytesToHex(mac);
    const sigBytes = hexToBytes(signature);
    const macBytes = hexToBytes(macHex);
    return constantTimeEqual(macBytes, sigBytes);
  } catch {
    return false;
  }
}

/**
 * Verify a SignedResponse (Node-only synchronous variant).
 *
 * Useful for server-side scripts & tests where async is inconvenient.
 */
export function verifySignedResponseSyncNode(
  res: SignedResponse,
  secret: string,
  opts: VerifyOptions = {}
): boolean {
  try {
    if (!res || typeof res !== "object") return false;
    const { payload, signature, ts } = res as SignedResponse;
    if (!signature || !ts || typeof signature !== "string" || typeof ts !== "string") return false;

    const maxSkew = Number.isFinite(opts.maxSkewSeconds as number) ? (opts.maxSkewSeconds as number) : 300;
    const now = Math.floor(Date.now() / 1000);
    const tsNum = Number.parseInt(ts, 10);
    if (!Number.isFinite(tsNum) || Math.abs(now - tsNum) > maxSkew) return false;

    const canonical = stableStringify(payload ?? {});
    const toSign = `${canonical}|${ts}`;

    const mac = hmacSha256SyncNode(secret, toSign);
    const macHex = bytesToHex(mac);
    const sigBytes = hexToBytes(signature);
    const macBytes = hexToBytes(macHex);
    return constantTimeEqual(macBytes, sigBytes);
  } catch {
    return false;
  }
}
