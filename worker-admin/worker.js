// Publicação automatizada: validação da integração GitHub e Cloudflare.
import { authorized } from "./access.js";

function b64url(bytes) {
  return btoa(String.fromCharCode(...bytes))
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/, "");
}

function der(tag, bytes) {
  const n = bytes.length;
  const len = n < 128 ? [n] :
    n < 256 ? [129, n] :
    [130, n >> 8, n & 255];
  return new Uint8Array([tag, ...len, ...bytes]);
}

export default {
  async fetch(request, env) {
    if (!await authorized(request, env)) {
      return Response.json({erro: "Acesso não autorizado"}, {status: 403, headers: {"Cache-Control": "no-store"}});
    }
    if (request.method !== "GET") {
      return new Response(null, {status: 405, headers: {Allow: "GET", "Cache-Control": "no-store"}});
    }
    try {
      const pem = env.GITHUB_PRIVATE_KEY.trim();
      let key = Uint8Array.from(
        atob(pem.replace(/-----[^-]+-----/g, "")
          .replace(/\s/g, "")),
        c => c.charCodeAt(0)
      );

      if (pem.includes("BEGIN RSA PRIVATE KEY")) {
        key = der(48, new Uint8Array([
          2, 1, 0,
          48, 13, 6, 9, 42, 134, 72, 134,
          247, 13, 1, 1, 1, 5, 0,
          ...der(4, key)
        ]));
      }

      const privateKey = await crypto.subtle.importKey(
        "pkcs8", key,
        {name: "RSASSA-PKCS1-v1_5", hash: "SHA-256"},
        false, ["sign"]
      );

      const enc = new TextEncoder();
      const now = Math.floor(Date.now() / 1000);
      const jwt = [
        b64url(enc.encode(JSON.stringify({
          alg: "RS256", typ: "JWT"
        }))),
        b64url(enc.encode(JSON.stringify({
          iat: now - 60,
          exp: now + 300,
          iss: env.GITHUB_APP_ID
        })))
      ].join(".");

      const signature = await crypto.subtle.sign(
        "RSASSA-PKCS1-v1_5",
        privateKey, enc.encode(jwt)
      );

      const response = await fetch(
        "https://api.github.com/app/installations/" +
        env.GITHUB_INSTALLATION_ID,
        {
          headers: {
            Authorization: "Bearer " + jwt + "." +
              b64url(new Uint8Array(signature)),
            Accept: "application/vnd.github+json",
            "User-Agent": "SindServ-Admin"
          }
        }
      );

      return Response.json({
        sistema: "SindServ Porto Feliz",
        github: response.ok ? "Conectado" : "Falha",
        status: response.status,
        acesso: "Autorizado"
      }, {status: response.ok ? 200 : 502, headers: {"Cache-Control": "no-store"}});

    } catch {
      return Response.json({
        github: "Falha na autenticacao"
      }, {status: 500});
    }
  }
};
