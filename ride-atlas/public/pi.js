const piEl=id=>document.getElementById(id);
let piBusy=false, piLastStatus=null;
async function piRequest(action){const r=await fetch('/api/pi',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({action})});const d=await r.json();if(r.status===401){location.assign('/login');throw Error('Please sign in.')}if(!r.ok)throw Error(d.error||'Could not reach ride control.');return d;}
async function piRefresh(){
 try{const data=await piRequest('status'),status=data.ride?.status;
  piEl('pi-connection').textContent=data.online?'PI ONLINE':data.paired?'PI OFFLINE':'NOT CONNECTED';
  const text={starting:'Sending your start request to the Pi…',preparing:'Preparing sensors and the live model…',running:'Recording your ride and recognising events.',stopping:'Stopping safely. Keep the Pi powered on.',finalizing:'Processing your ride and saving the report…',completed:'Ride complete. Your report is saved in the ride selector.',failed:data.ride?.error||'The ride could not be completed. Check the Pi logs.'};
  piEl('pi-message').textContent=status&&text[status]?text[status]:data.online?'Ready to start a ride.':'Connect the Pi to the internet and start its agent.';
  const active=['starting','preparing','running','stopping','finalizing'].includes(status);
  piEl('pi-start').disabled=piBusy||!data.online||active;
  piEl('pi-stop').disabled=piBusy||!['starting','preparing','running'].includes(status);
  piEl('pi-pair').disabled=piBusy||active;
  if(status==='completed' && piLastStatus && piLastStatus!=='completed' && typeof refreshRides==='function') await refreshRides('pi_'+data.ride.id);
  piLastStatus=status||null;
 }catch(e){piEl('pi-message').textContent=e.message;piEl('pi-connection').textContent='UNAVAILABLE';piEl('pi-start').disabled=true;piEl('pi-stop').disabled=true;}
}
async function piAction(action){piBusy=true;let error;piEl('pi-start').disabled=piEl('pi-stop').disabled=piEl('pi-pair').disabled=true;try{await piRequest(action)}catch(e){error=e.message}finally{piBusy=false;await piRefresh();if(error)piEl('pi-message').textContent=error}}
piEl('pi-start').addEventListener('click',()=>piAction('start'));
piEl('pi-stop').addEventListener('click',()=>piAction('stop'));
piEl('pi-pair').addEventListener('click',async()=>{if(!confirm('Connect or replace the Pi for this account? Any previous Pi key will stop working.'))return;try{const d=await piRequest('pair');piEl('pi-key').textContent=d.key;piEl('pi-key-panel').hidden=false;await piRefresh()}catch(e){piEl('pi-message').textContent=e.message}});
piEl('pi-copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(piEl('pi-key').textContent);piEl('pi-copy').textContent='Copied'}catch{piEl('pi-message').textContent='Select and copy the device key shown below.'}});
piRefresh();setInterval(piRefresh,5000);
