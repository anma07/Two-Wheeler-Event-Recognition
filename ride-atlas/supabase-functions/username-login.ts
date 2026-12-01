// Resolve a username on the server, then let Supabase Auth verify the password.
// This function must never return the service-role key or another user's email.
const allowedOrigin = 'https://ride-atlas-dashboard.cloudywallaby32.chatgpt.site';
const url = Deno.env.get('SUPABASE_URL')!;
const serviceKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const publicKey = Deno.env.get('SUPABASE_ANON_KEY')!;

function response(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: {
    'content-type': 'application/json', 'cache-control': 'no-store',
    'access-control-allow-origin': allowedOrigin,
    'access-control-allow-methods': 'POST, OPTIONS',
    'access-control-allow-headers': 'content-type, apikey, authorization',
  }});
}
const adminHeaders = { apikey: serviceKey, authorization: `Bearer ${serviceKey}`, 'content-type': 'application/json' };
const timedFetch = (url: string, init: RequestInit = {}) => fetch(url, { ...init, signal: AbortSignal.timeout(8000) });

Deno.serve(async (req: Request) => {
  if (req.method === 'OPTIONS') return response({}, 200);
  if (req.method !== 'POST') return response({ error: 'Method not allowed' }, 405);
  if (Number(req.headers.get('content-length') || 0) > 4096) return response({ error: 'Invalid request' }, 400);
  try {
    const body = await req.json();
    const username = typeof body.username === 'string' ? body.username.trim().toLowerCase() : '';
    const password = typeof body.password === 'string' ? body.password : '';
    if (!/^[a-z0-9_]{3,32}$/.test(username) || !password || password.length > 1024)
      return response({ error: 'Invalid username or password.' }, 401);

    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(username));
    const hash = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
    const limit = await timedFetch(`${url}/rest/v1/rpc/consume_ride_login_attempt`, { method: 'POST', headers: adminHeaders, body: JSON.stringify({ p_hash: hash }) });
    if (!limit.ok) throw new Error('rate limit unavailable');
    if (!await limit.json()) return response({ error: 'Too many attempts. Please try again in 15 minutes.' }, 429);

    const lookup = await timedFetch(`${url}/rest/v1/ride_usernames?username=eq.${encodeURIComponent(username)}&select=user_id&limit=1`, { headers: adminHeaders });
    if (!lookup.ok) throw new Error('lookup unavailable');
    const rows = await lookup.json();
    let email = 'not-a-real-user@invalid.example';
    if (rows.length) {
      const userResponse = await timedFetch(`${url}/auth/v1/admin/users/${encodeURIComponent(rows[0].user_id)}`, { headers: adminHeaders });
      if (!userResponse.ok) throw new Error('account unavailable');
      const user = await userResponse.json();
      if (typeof user.email === 'string') email = user.email;
    }
    const login = await timedFetch(`${url}/auth/v1/token?grant_type=password`, {
      method: 'POST', headers: { apikey: publicKey, 'content-type': 'application/json' }, body: JSON.stringify({ email, password }),
    });
    if (!login.ok) return response({ error: 'Invalid username or password, or account not confirmed.' }, 401);
    const session = await login.json();
    return response({ access_token: session.access_token, refresh_token: session.refresh_token, expires_in: session.expires_in, token_type: session.token_type });
  } catch (_error) {
    return response({ error: 'Sign-in is temporarily unavailable. Please try again.' }, 503);
  }
});
