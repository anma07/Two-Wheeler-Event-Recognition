# Ride Atlas

Ride Atlas displays ride reports with per-user Supabase authentication and storage. The hosted app uses username and password sign-in; an email address is collected at registration for verification and password recovery.

The application is in `app/` and `public/`. `supabase-functions/username-login.ts` is the separately deployed Supabase Edge Function that resolves a username and verifies the password through Supabase Auth. The function uses Supabase-provided server-side keys and must not expose them to clients. Ride data is stored in `public.ride_reports`; its row-level policies restrict access to the record owner. Database migrations are recorded in the associated Supabase project.

For local development, install dependencies with `npm ci` and run `npm run dev`. The published app's origin is intentionally enforced on account and save requests, and its authentication cookies require HTTPS; use the deployed site for end-to-end account testing. Run `node node_modules/typescript/bin/tsc --noEmit` and `npm run build` for checks.

An import accepts `report.json` and optionally `events.csv`, `event_metrics.csv`, and `report.md`. Imported reports are saved to the signed-in user's cloud account. Existing static sample files are not bundled into the public app.
