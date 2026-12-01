export const SUPABASE = 'https://gtcpvpbabjfvsumwqjgp.supabase.co';
export const KEY = 'sb_publishable_DArBU2Xr-K2uwyopuc63BQ_fO9fCuLH';
export const ORIGIN = 'https://ride-atlas-dashboard.cloudywallaby32.chatgpt.site';
export const noStore = { 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };
export function secureHeaders(contentType = 'application/json') {
  return new Headers({ ...noStore, 'content-type': contentType, 'x-frame-options': 'DENY', 'referrer-policy': 'no-referrer' });
}
export function validOrigin(req: Request) { return req.headers.get('origin') === ORIGIN; }
function getCookie(req: Request, name: string) {
  return (req.headers.get('cookie') || '').split(';').map(x => x.trim()).find(x => x.startsWith(name + '='))?.slice(name.length + 1) || '';
}
const options = '; Path=/; Secure; HttpOnly; SameSite=Lax';
export function sessionCookies(access: string, refresh: string, expiresIn = 3600) {
  return [`__Host-ra-access=${access}${options}; Max-Age=${Math.max(60,Math.min(3600,expiresIn))}`,
          `__Host-ra-refresh=${refresh}${options}; Max-Age=2592000`];
}
export function clearCookies() { return [`__Host-ra-access=${options}; Max-Age=0`, `__Host-ra-refresh=${options}; Max-Age=0`]; }
async function validate(token: string) {
  if (!token) return null;
  const r = await fetch(`${SUPABASE}/auth/v1/user`, { headers: { apikey: KEY, authorization: `Bearer ${token}` }, cache: 'no-store' });
  if (!r.ok) return null;
  const user = await r.json() as {id?: unknown};
  return typeof user?.id === 'string' ? {id:user.id} : null;
}
export async function sessionFor(req: Request) {
  try {
    let access = getCookie(req, '__Host-ra-access');
    let user = await validate(access);
    if (user?.id) return { access, user, cookies: [] as string[] };
    const refresh = getCookie(req, '__Host-ra-refresh');
    if (!refresh) return null;
    const res = await fetch(`${SUPABASE}/auth/v1/token?grant_type=refresh_token`, { method:'POST', headers:{ apikey:KEY, 'content-type':'application/json' }, body:JSON.stringify({ refresh_token:refresh }), cache:'no-store' });
    if (!res.ok) return null;
    const session = await res.json() as {access_token:string; refresh_token:string; expires_in:number};
    access = session.access_token;
    user = await validate(access);
    if (!user?.id || !session.refresh_token) return null;
    return { access, user, cookies:sessionCookies(access, session.refresh_token, session.expires_in) };
  } catch { return null; }
}
export function json(body: unknown, status = 200, cookies: string[] = []) {
  const headers = secureHeaders();
  cookies.forEach(c => headers.append('set-cookie', c));
  return new Response(JSON.stringify(body), { status, headers });
}
