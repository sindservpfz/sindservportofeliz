// Fail closed: require a signed Cloudflare Access application token.
const ISSUER = "https://crimson-base-40fe.cloudflareaccess.com";
function decode(s) {
  if (!/^[A-Za-z0-9_-]+$/.test(s)) throw Error("invalid encoding");
  return Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/").padEnd(Math.ceil(s.length/4)*4,"=")), c=>c.charCodeAt(0));
}
export async function authorized(request, env) {
  try {
    const audience = env.ACCESS_AUD?.trim();
    const allowed = (env.ADMIN_EMAILS || "").split(",").map(x=>x.trim().toLowerCase()).filter(Boolean);
    const token = request.headers.get("Cf-Access-Jwt-Assertion");
    if (!audience || !allowed.length || !token || token.length > 16384) return false;
    const parts = token.split(".");
    if (parts.length !== 3) return false;
    const [h,p,s] = parts;
    const header = JSON.parse(new TextDecoder().decode(decode(h)));
    if (header.alg !== "RS256" || typeof header.kid !== "string") return false;
    const response = await fetch(ISSUER+"/cdn-cgi/access/certs",{redirect:"error"});
    if (!response.ok) return false;
    const {keys} = await response.json();
    const jwk = keys.find(k=>k.kid===header.kid && k.kty==="RSA");
    if (!jwk) return false;
    const key = await crypto.subtle.importKey("jwk",jwk,{name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"},false,["verify"]);
    if (!await crypto.subtle.verify("RSASSA-PKCS1-v1_5",key,decode(s),new TextEncoder().encode(h+"."+p))) return false;
    const c = JSON.parse(new TextDecoder().decode(decode(p)));
    const now = Math.floor(Date.now()/1000);
    return c.iss===ISSUER && Array.isArray(c.aud) && c.aud.includes(audience)
      && Number.isFinite(c.exp) && c.exp>now
      && Number.isFinite(c.iat) && c.iat<=now+30
      && (c.nbf===undefined || (Number.isFinite(c.nbf)&&c.nbf<=now))
      && c.type==="app" && typeof c.email==="string" && allowed.includes(c.email.toLowerCase());
  } catch { return false; }
}
