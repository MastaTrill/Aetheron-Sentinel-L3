# Sentinel L3 release audit — 2026-10-14

This file documents release gates only; it does not authorize mainnet writes.

## Canonical ownership
Sentinel security contracts and release evidence live here. AETH token, presale, staking and frontend authority remain in `MastaTrill/Aetheron_platform`. `MastaTrill/Aetheron` is legacy.

## Release classification
- Legacy Base SENTINEL token: `0x8c1eb8db47d52a8b5e2b1eb4e5ec9491ce030ba3`, **legacy/non-canonical**.
- Prepared replacement address: `0x7C7528F49BdB879e5E10C93503E6590665c13FC8`, **not confirmed deployed**.
- Mainnet replacement deployment receipt, post-deployment authority/RPC checks, buy/sell smoke and immutable evidence: **pending** per `docs/SENTINEL_TOKEN_MAINNET.md`.

## Release gates
- [ ] Verify current main HEAD, contract compilation, unit/fuzz/invariant tests and security checks.
- [ ] Check role ownership, privileged entry points, bridge protection, deployment manifest and authorization against exact commit.
- [ ] Verify Base Sepolia rehearsal and current Base Mainnet RPC independently.
- [ ] Resolve pending major-version dependency PRs (including Express 5) only after compatibility tests.
- [ ] Diagnose Vercel deployment-blocked status separately from application test failures.
- [ ] Reconcile release evidence and runtime bytecode before changing production integrations.
- [ ] Preserve all historical addresses and evidence; no signing, migration, pool, mint, liquidity or mainnet transaction without explicit independent authorization.

## Current CI finding
The inspected HEAD reports a failing Vercel status linking to `https://vercel.com/knowledge/why-is-my-account-deployment-blocked`. This alone does not identify an application defect.

## Update 2026-12-02 (status of items above; all release gates remain closed)
- **Vercel/CI finding:** the Vercel deploy was failing for an account billing/suspension reason, not an application defect (Dashboard run 46919100503 on `a818946`: "Your account has been suspended. To reactivate your subscription, add a valid payment method."). PR #1092 (`a85552a`) replaced the Vercel deploy job with `.github/workflows/deploy-dashboard-cloudflare.yml` (Cloudflare Pages). That workflow skips the deploy without failing when the Cloudflare secrets are absent. Verified since: the Cloudflare and Supabase secrets were set on 2026-12-02, Cloudflare Pages deploys run on `main` (current head `6295ceb`), the dashboard is live at https://aetheron-sentinel-dashboard.pages.dev, and the `/api/sentinel` proxy to the Render gateway via api.aetrs.com was verified end-to-end on 2026-12-02 and again on 2026-12-04 (including PR #1098's dashboard logs-panel fix).
- **Dependency advisories:** the dashboard npm lockfile advisories (cross-spawn, zod, ws, minimatch) were addressed by #1089, #1090 and #1091, and the OpenZeppelin submodule bump #1054 is merged. A local `npm audit --audit-level=moderate` (including dev dependencies) on the root package at `a85552a` reported 0 vulnerabilities on 2026-12-02. The "Express 5 / major-version PRs" item above is unchanged and still pending.
- **Unchanged:** the replacement token is still recorded as not deployed in `docs/RELEASE_EXECUTION.md`; Base Sepolia rehearsal and independent Base Mainnet RPC verification are still unchecked here; `purchaseAuthorized` and `liquidityAuthorized` are not changed by this note, and no authorization is implied.
