# Ride Atlas

Ride Atlas displays ride reports with per-user Supabase authentication and storage. The hosted app uses username and password sign-in; an email address is collected at registration for verification and password recovery.

The application is in `app/` and `public/`. `supabase-functions/username-login.ts` is the separately deployed Supabase Edge Function that resolves a username and verifies the password through Supabase Auth. The function uses Supabase-provided server-side keys and must not expose them to clients. Ride data is stored in `public.ride_reports`; its row-level policies restrict access to the record owner. Database migrations are recorded in the associated Supabase project.

For local development, install dependencies with `npm ci` and run `npm run dev`. The published app's origin is intentionally enforced on account and save requests, and its authentication cookies require HTTPS; use the deployed site for end-to-end account testing. Run `node node_modules/typescript/bin/tsc --noEmit` and `npm run build` for checks.

An import accepts `report.json` and optionally `events.csv`, `event_metrics.csv`, and `report.md`. Imported reports are saved to the signed-in user's cloud account. Existing static sample files are not bundled into the public app.

## Source layout and configuration

| Location | Responsibility |
|---|---|
| `app/dashboard.html`, `public/app.js`, `public/story.css`, `public/styles.css` | Dashboard and report visualisation |
| `app/api/auth/route.ts`, `app/login/` | Account request handling and login UI |
| `app/api/rides/route.ts` | Account-scoped report persistence requests |
| `lib/ride-session.ts` | Supabase endpoint, configured app origin, session validation/refresh and cookies |
| `app/api/pi/route.ts`, `public/pi.js` | Dashboard Pi-control proxy and UI |
| `pi/atlas_agent.py` | Pi bridge reusing the existing RideControl agent |
| `supabase-functions/` | Separately deployed function sources and Pi-control schema SQL |

Node is constrained to `>=22.13.0` by `package.json`. The build tooling uses Vite/vinext with Cloudflare tooling. From this directory:

```bash
npm ci
npm run dev
node node_modules/typescript/bin/tsc --noEmit
npm run build
```

`npm run start` serves a built local worker and therefore requires build output first. Local rendering/build checks do not establish that hosted authentication, database policies or device control work.

The Supabase project endpoint and permitted application origin are currently configured in `lib/ride-session.ts`; the Pi function endpoint is configured in `pi/atlas_agent.py`. They are not generic environment-driven settings. Adapting the app to another deployment requires coordinated configuration and independently deployed backend resources. The username-login and pi-control functions are not deployed merely by running `npm run build`.

## Connect a Pi

Follow [pi/README.md](pi/README.md) to pair a device, run the real or simulated agent, and upload completed reports. The Pi uses the same collector and model as the rest of the repository. During recording its default classifier is sensor-only; the browser does not run inference. Simulation creates synthetic reports.

`supabase-functions/pi-control.sql` and `pi-control.ts` describe additional backend resources for pairing/control. These files alone do not prove that a particular hosted project has deployed them. The earlier shared-team [RideControl/Flutter stack](../Code/Deployment/RideControl/README.md) is an alternative; its tokens and API protocol differ from Atlas pairing.

## Report contract and limitations

The main report producer is [ride_report.py](../Code/ML/ride_report.py), or the collector's final live workflow. Atlas imports or receives report artifacts; raw camera recordings remain on the recording machine unless transferred separately. Start/stop commands require agent connectivity and completed upload requires final artifacts. See the Pi guide for timeouts, retries and failure states.

Scores are configurable 1–10 heuristics derived from event measurements. They are not independently validated safety ratings. The saved ten-ride event-classifier accuracy is a separate metric. See [ML documentation](../Code/ML/README.md) for the exact model, score calculation and missing-data behaviour.
