import { SUPABASE, KEY, ORIGIN, validOrigin, json, sessionCookies, clearCookies, sessionFor } from '@/lib/ride-session';
export const dynamic = 'force-dynamic';
export async function POST(req: Request) {
  if (!validOrigin(req)) return json({ error:'Request rejected.' }, 403);
  if (Number(req.headers.get('content-length') || 0) > 8192) return json({ error:'Request too large.' }, 413);
  try {
    const raw = await req.text();
    if (raw.length > 8192) return json({ error:'Request too large.' }, 413);
    const body = JSON.parse(raw) as Record<string, unknown>;
    if (!body || typeof body !== 'object' || Array.isArray(body)) return json({error:'Invalid request.'},400);
    const username = typeof body.username === 'string' ? body.username.trim().toLowerCase() : '';
    const email = typeof body.email === 'string' ? body.email.trim() : '';
    const password = typeof body.password === 'string' ? body.password : '';
    if (body.action === 'logout') {
      const session = await sessionFor(req);
      if (session) { try { await fetch(`${SUPABASE}/auth/v1/logout`, { method:'POST', headers:{ apikey:KEY, authorization:`Bearer ${session.access}` } }); } catch {} }
      return json({ ok:true }, 200, clearCookies());
    }
    if (body.action === 'recovery') {
      if (!email || email.length > 254) return json({ error:'Enter a valid email address.' }, 400);
      const r = await fetch(`${SUPABASE}/auth/v1/recover?redirect_to=${encodeURIComponent(ORIGIN + '/login')}`, { method:'POST', headers:{ apikey:KEY, 'content-type':'application/json' }, body:JSON.stringify({ email }) });
      if (r.status >= 500) return json({error:'Recovery is temporarily unavailable. Please try again.'},503);
      if (r.status === 429) return json({error:'Too many requests. Please try again later.'},429);
      return json({ message:'If an account exists for that email, a recovery link has been sent.' });
    }
    if (body.action === 'reset') {
      if (typeof body.token !== 'string' || body.token.length > 8192 || password.length < 8 || password.length > 1024) return json({error:'Enter a password of at least 8 characters.'},400);
      const r = await fetch(`${SUPABASE}/auth/v1/user`, { method:'PUT', headers:{ apikey:KEY, authorization:`Bearer ${body.token}`, 'content-type':'application/json' }, body:JSON.stringify({ password }) });
      return r.ok ? json({ message:'Password updated. You can now sign in.' }) : json({ error:'This recovery link is invalid or expired.' }, 400);
    }
    if (!/^[a-z0-9_]{3,32}$/.test(username) || !password || password.length > 1024) return json({ error:'Enter a valid username and password.' }, 400);
    if (body.action === 'signup') {
      if (!email || email.length > 254 || password.length < 8) return json({ error:'Enter an email address and a password of at least 8 characters.' },400);
      const r = await fetch(`${SUPABASE}/auth/v1/signup?redirect_to=${encodeURIComponent(ORIGIN + '/login')}`, { method:'POST', headers:{ apikey:KEY, 'content-type':'application/json' }, body:JSON.stringify({ email, password, data:{ username } }) });
      if (!r.ok) return json({ error:'Could not create the account. Check your details or choose another username.' }, 400);
      return json({ message:'Check your email for a confirmation link before signing in.' });
    }
    if (body.action === 'login') {
      const r = await fetch(`${SUPABASE}/functions/v1/username-login`, { method:'POST', headers:{ apikey:KEY, 'content-type':'application/json' }, body:JSON.stringify({ username,password }) });
      const data = await r.json() as { error?: string; access_token?: string; refresh_token?: string; expires_in?: number };
      if (!r.ok) return json({ error:data.error || 'Sign-in failed.' }, r.status);
      if (!data.access_token || !data.refresh_token) return json({ error:'Sign-in is temporarily unavailable.' }, 503);
      return json({ok:true}, 200, sessionCookies(data.access_token, data.refresh_token, data.expires_in));
    }
    return json({error:'Invalid request.'},400);
  } catch { return json({error:'Service temporarily unavailable.'},503); }
}
