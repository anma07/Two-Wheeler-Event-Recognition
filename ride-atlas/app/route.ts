import dashboard from './dashboard.html?raw';
import { sessionFor, secureHeaders } from '@/lib/ride-session';
export const dynamic = 'force-dynamic';
export async function GET(req: Request) {
  const session = await sessionFor(req);
  if (!session) return Response.redirect(new URL('/login', req.url), 303);
  const headers = secureHeaders('text/html; charset=utf-8');
  session.cookies.forEach(c => headers.append('set-cookie', c));
  return new Response(dashboard, { headers });
}
