// Only this trusted function can read device hashes or operate the control tables.
const url = Deno.env.get('SUPABASE_URL')!;
const service = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const anon = Deno.env.get('SUPABASE_ANON_KEY')!;
const admin = {apikey:service, authorization:`Bearer ${service}`, 'content-type':'application/json'};
const active = ['starting','preparing','running','stopping','finalizing'];
const respond = (value:unknown, status=200) => new Response(JSON.stringify(value), {status,headers:{'content-type':'application/json','cache-control':'no-store'}});
async function db(path:string, method='GET', body?:unknown) {
  const r=await fetch(`${url}/rest/v1/${path}`,{method,headers:{...admin,prefer:'return=representation'},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(10000)});
  const data=await r.json().catch(()=>null); if(!r.ok) throw new Error(`database:${r.status}:${data?.code||''}`); return data;
}
const digest=async(s:string)=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))),v=>v.toString(16).padStart(2,'0')).join('');
const rand=()=>Array.from(crypto.getRandomValues(new Uint8Array(32)),v=>v.toString(16).padStart(2,'0')).join('');
const filter=(s:string)=>encodeURIComponent(s);
const stamp=()=>new Date().toISOString();
Deno.serve(async(req:Request)=>{
 if(req.method!=='POST')return respond({error:'Method not allowed.'},405);
 if(Number(req.headers.get('content-length')||0)>6000000)return respond({error:'Request too large.'},413);
 try {
  const raw=await req.text();if(raw.length>6000000)return respond({error:'Request too large.'},413);
  const body=JSON.parse(raw); if(!body||typeof body!=='object'||Array.isArray(body))return respond({error:'Invalid request.'},400);
  if(body.actor==='device'){
   if(typeof body.key!=='string'||!/^[a-f0-9]{64}$/.test(body.key))return respond({error:'Device not authorized.'},401);
   const hash=await digest(body.key);const devices=await db(`atlas_devices?token_hash=eq.${hash}&select=id,user_id`);
   const dev=devices[0];if(!dev)return respond({error:'Device not authorized.'},401);
   if(body.action==='poll'){
    await db(`atlas_devices?id=eq.${dev.id}`,'PATCH',{last_seen:stamp()});
    const rows=await db(`atlas_recordings?device_id=eq.${dev.id}&status=in.(${active.join(',')})&order=created_at.desc&limit=1`);
    const ride=rows[0];
    if(ride?.status==='starting' && Date.now()-Date.parse(ride.created_at)>45000){await db(`atlas_recordings?id=eq.${ride.id}&status=eq.starting`,'PATCH',{status:'failed',error:'The Pi did not accept the start request in time. Please start again.',updated_at:stamp()});return respond({ride:null});}
    return respond({ride:ride?{id:ride.id,status:ride.status}:null});
   }
   if(typeof body.id!=='string'||!/^[a-f0-9-]{36}$/.test(body.id))return respond({error:'Invalid ride.'},400);
   const rows=await db(`atlas_recordings?id=eq.${filter(body.id)}&device_id=eq.${dev.id}&limit=1`);const ride=rows[0];if(!ride)return respond({error:'Ride not found.'},404);
   if(body.action==='preparing'||body.action==='running'||body.action==='finalizing'||body.action==='failed'){
    const allowed=body.action==='preparing'?'starting':body.action==='running'?'preparing':body.action==='finalizing'?'starting,preparing,running,stopping':'starting,preparing,running,stopping,finalizing';
    const changed=await db(`atlas_recordings?id=eq.${ride.id}&status=in.(${allowed})`,'PATCH',{status:body.action,error:body.action==='failed'?String(body.error||'Recording failed.').slice(0,500):null,updated_at:stamp()});
    return respond({ok:true,status:changed[0]?.status||ride.status});
   }
   if(body.action==='complete'){
    if(ride.status==='completed')return respond({ok:true});
    if(ride.status!=='finalizing')return respond({error:'Ride is not ready for upload.'},409);
    if(!body.report||typeof body.report!=='object'||Array.isArray(body.report)||!Array.isArray(body.events)||!Array.isArray(body.metrics)||typeof body.report_text!=='string'||!body.report_text.trim()||typeof body.report.run!=='string'||!Number.isFinite(body.report.overall))return respond({error:'Invalid report files.'},400);
    const payload={user_id:dev.user_id,ride_id:`pi_${ride.id}`,report:body.report,events:body.events,metrics:body.metrics,report_text:body.report_text};
    try{await db('ride_reports','POST',payload)}catch(e){if(!(e instanceof Error&&e.message.includes('23505')))throw e;}
    await db(`atlas_recordings?id=eq.${ride.id}&status=eq.finalizing`,'PATCH',{status:'completed',updated_at:stamp()});return respond({ok:true});
   }
   return respond({error:'Invalid action.'},400);
  }
  const authorization=req.headers.get('authorization')||'';
  if(!authorization.startsWith('Bearer '))return respond({error:'Please sign in.'},401);
  const userRes=await fetch(`${url}/auth/v1/user`,{headers:{apikey:anon,authorization},signal:AbortSignal.timeout(10000)});
  if(!userRes.ok)return respond({error:'Please sign in.'},401);const user=await userRes.json();if(!user.id)return respond({error:'Please sign in.'},401);
  const devices=await db(`atlas_devices?user_id=eq.${filter(user.id)}&select=id,last_seen`);let dev=devices[0];
  if(body.action==='pair'){
   if(dev){const ongoing=await db(`atlas_recordings?device_id=eq.${dev.id}&status=in.(${active.join(',')})&select=id&limit=1`);if(ongoing.length)return respond({error:'Finish the current ride before changing the Pi key.'},409)}
   const key=rand(),hash=await digest(key);
   if(dev)await db(`atlas_devices?id=eq.${dev.id}`,'PATCH',{token_hash:hash,last_seen:null});else await db('atlas_devices','POST',{user_id:user.id,token_hash:hash});
   return respond({key});
  }
  if(body.action==='status'){
   if(!dev)return respond({paired:false,online:false,ride:null});
   const rides=await db(`atlas_recordings?user_id=eq.${filter(user.id)}&order=created_at.desc&limit=1&select=id,status,error,created_at,updated_at`);
   return respond({paired:true,online:!!dev.last_seen&&Date.now()-Date.parse(dev.last_seen)<20000,ride:rides[0]||null});
  }
  if(!dev)return respond({error:'Connect your Pi first.'},400);
  if(body.action==='start'){
   if(!dev.last_seen||Date.now()-Date.parse(dev.last_seen)>=20000)return respond({error:'The Pi is offline. Start its agent and try again.'},409);
   try {const r=await db('atlas_recordings','POST',{device_id:dev.id,user_id:user.id,status:'starting'});return respond({ride:r[0]});}catch(e){if(e instanceof Error&&e.message.includes('23505'))return respond({error:'A ride is already active.'},409);throw e;}
  }
  if(body.action==='stop'){
   const r=await db(`atlas_recordings?device_id=eq.${dev.id}&user_id=eq.${filter(user.id)}&status=in.(starting,preparing,running)`,'PATCH',{status:'stopping',updated_at:stamp()});
   if(!r.length)return respond({error:'No active ride to stop.'},409);return respond({ride:r[0]});
  }
  return respond({error:'Invalid action.'},400);
 } catch(e){console.error('pi-control request failed',e instanceof Error?e.message:'unknown');return respond({error:'Ride control is temporarily unavailable.'},503);}
});
