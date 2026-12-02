"""Ride Atlas bridge for the existing Pi collector. Never run two agents at once."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import UUID

ROOT = Path(__file__).resolve().parents[2]
WORKER = ROOT / 'Code/Deployment/RideControl/agent.py'
STATE = Path(os.environ.get('RIDE_STATE_DIR', ROOT / 'ride_state')).resolve()
ENDPOINT = 'https://gtcpvpbabjfvsumwqjgp.supabase.co/functions/v1/pi-control'
PUBLIC_KEY = 'sb_publishable_DArBU2Xr-K2uwyopuc63BQ_fO9fCuLH'

def api(action, **payload):
    body = json.dumps({'actor': 'device', 'key': os.environ['ATLAS_PI_KEY'], 'action': action, **payload}, allow_nan=False).encode()
    req = Request(ENDPOINT, data=body, method='POST', headers={'apikey': PUBLIC_KEY, 'Content-Type': 'application/json'})
    with urlopen(req, timeout=20) as response:
        return json.load(response)

def csv_rows(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def clean(value):
    if isinstance(value, float) and not math.isfinite(value): return None
    if isinstance(value, dict): return {k: clean(v) for k, v in value.items()}
    if isinstance(value, list): return [clean(v) for v in value]
    return value

def upload(ride_id, result, simulate):
    markdown = Path(result['path'])
    folder = markdown.parent
    if simulate:
        report = {'run': 'simulated_' + ride_id, 'overall': 10, 'partial': True, 'categories': {}, 'events': {}}
        events, metrics = [], []
    else:
        report = clean(json.loads((folder / 'report.json').read_text(encoding='utf-8')))
        events = csv_rows(folder / 'events.csv')
        metrics = csv_rows(folder / 'event_metrics.csv')
    api('complete', id=ride_id, report=report, events=events, metrics=metrics, report_text=markdown.read_text(encoding='utf-8'))

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--simulate',action='store_true'); args=parser.parse_args()
    key=os.environ.get('ATLAS_PI_KEY','')
    if len(key)!=64 or any(c not in '0123456789abcdef' for c in key):
        raise SystemExit('Set ATLAS_PI_KEY to the device key from Ride Atlas.')
    proc=None
    print('Ride Atlas Pi agent connected; waiting for a ride.', flush=True)
    while True:
        try:
            ride=api('poll').get('ride')
            if not ride:
                time.sleep(2); continue
            ride_id=str(UUID(ride['id'])); state=ride['status']; folder=STATE / ride_id
            folder.mkdir(parents=True,exist_ok=True)
            if state=='starting':
                # A stop can race acceptance; never start unless the server confirms preparation.
                state=api('preparing',id=ride_id)['status']
            if state=='stopping': (folder / 'stop').touch()
            result_file=folder / 'result.json'
            if result_file.exists():
                result=json.loads(result_file.read_text())
                if 'error' in result:
                    api('failed',id=ride_id,error=result['error'])
                elif state!='finalizing':
                    api('finalizing',id=ride_id)
                else:
                    try: upload(ride_id,result,args.simulate)
                    except (OSError, ValueError, KeyError) as exc: api('failed',id=ride_id,error='Could not read complete report files: '+str(exc)[:300])
            else:
                if state in ('preparing','running','stopping') and (proc is None or proc.poll() is not None):
                    cmd=[sys.executable,str(WORKER),'--worker',ride_id]
                    if args.simulate: cmd.append('--simulate')
                    proc=subprocess.Popen(cmd,start_new_session=True)
                status=folder / 'status.json'
                phase=json.loads(status.read_text()).get('phase') if status.exists() else None
                if state=='preparing' and phase=='recording': api('running',id=ride_id)
                elif state not in ('finalizing',) and phase in ('finalizing','complete','stopped','failed'): api('finalizing',id=ride_id)
        except HTTPError as exc:
            if exc.code==401: raise SystemExit('Pi key rejected. Pair the Pi again in Ride Atlas.')
            print(f'Ride Atlas HTTP {exc.code}; retrying.',flush=True)
        except (OSError,ValueError,KeyError) as exc:
            print(f'Ride Atlas connection or file issue: {exc}; retrying.',flush=True)
        time.sleep(2)

if __name__=='__main__': main()
