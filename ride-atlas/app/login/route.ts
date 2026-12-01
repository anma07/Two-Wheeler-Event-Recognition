import login from './login.html?raw';
import { secureHeaders } from '@/lib/ride-session';
export const dynamic = 'force-dynamic';
export async function GET() { return new Response(login, { headers:secureHeaders('text/html; charset=utf-8') }); }
