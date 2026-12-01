import { SUPABASE, KEY, validOrigin, sessionFor, json } from '@/lib/ride-session';
export const dynamic = 'force-dynamic';
export async function GET(req: Request) {
  const s=await sessionFor(req);if(!s)return json({error:'Please sign in again.'},401);
  try { const r=await fetch(`${SUPABASE}/rest/v1/ride_reports?select=ride_id,report,events,metrics,report_text&order=updated_at.desc`,{headers:{apikey:KEY,authorization:`Bearer ${s.access}`},cache:'no-store'});if(!r.ok)return json({error:'Could not load saved rides.'},502,s.cookies);return json({rides:await r.json()},200,s.cookies); } catch {return json({error:'Could not load saved rides.'},503,s.cookies)}
}
export async function POST(req: Request) {
  if(!validOrigin(req))return json({error:'Request rejected.'},403);
  if(Number(req.headers.get('content-length')||0)>6_000_000)return json({error:'Ride files are too large.'},413);
  const s=await sessionFor(req);if(!s)return json({error:'Please sign in again.'},401);
  try { const raw=await req.text();if(raw.length>6_000_000)return json({error:'Ride files are too large.'},413,s.cookies);const d=JSON.parse(raw) as Record<string, unknown>;if(!d||typeof d!=='object'||typeof d.ride_id!=='string'||d.ride_id.length<1||d.ride_id.length>200||!d.report||typeof d.report!=='object'||Array.isArray(d.report)||!Array.isArray(d.events)||!Array.isArray(d.metrics)||!(d.report_text==null||typeof d.report_text==='string'))return json({error:'Invalid ride data.'},400,s.cookies);
    const payload={ride_id:d.ride_id,user_id:s.user.id,report:d.report,events:d.events,metrics:d.metrics,report_text:d.report_text,updated_at:new Date().toISOString()};
    const replace=d.replace===true;const path=replace?`ride_reports?ride_id=eq.${encodeURIComponent(d.ride_id)}&user_id=eq.${encodeURIComponent(s.user.id)}`:'ride_reports';
    const r=await fetch(`${SUPABASE}/rest/v1/${path}`,{method:replace?'PATCH':'POST',headers:{apikey:KEY,authorization:`Bearer ${s.access}`,'content-type':'application/json',prefer:'return=representation'},body:JSON.stringify(payload)});
    if(r.status===409)return json({error:'A ride with this name already exists.',exists:true},409,s.cookies);
    if(!r.ok)return json({error:'Could not save the ride.'},502,s.cookies);
    const saved=await r.json();if(!Array.isArray(saved)||saved.length!==1)return json({error:'The ride was not saved.'},409,s.cookies);
    return json({ok:true},200,s.cookies);
  }catch{return json({error:'Could not save the ride.'},503,s.cookies)}
}
