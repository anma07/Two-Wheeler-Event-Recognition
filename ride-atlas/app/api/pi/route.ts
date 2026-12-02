import { SUPABASE, KEY, validOrigin, sessionFor, json } from '@/lib/ride-session';
export const dynamic = 'force-dynamic';
export async function POST(req: Request) {
  if (!validOrigin(req)) return json({error:'Request rejected.'},403);
  if (Number(req.headers.get('content-length')||0)>1024) return json({error:'Request too large.'},413);
  const session=await sessionFor(req); if(!session)return json({error:'Please sign in.'},401);
  try {
    const raw=await req.text(); if(raw.length>1024)return json({error:'Request too large.'},413,session.cookies);
    const body=JSON.parse(raw);
    if(!body||!['status','pair','start','stop'].includes(body.action))return json({error:'Invalid request.'},400,session.cookies);
    const r=await fetch(`${SUPABASE}/functions/v1/pi-control`,{method:'POST',headers:{apikey:KEY,authorization:`Bearer ${session.access}`,'content-type':'application/json'},body:JSON.stringify({action:body.action}),signal:AbortSignal.timeout(15000)});
    return json(await r.json(),r.status,session.cookies);
  } catch {return json({error:'Ride control is temporarily unavailable.'},503,session.cookies)}
}
