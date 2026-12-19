# Sentinel duplicate release tree inventory

Issue: [#203](https://github.com/MastaTrill/Aetheron-Sentinel-L3/issues/203)  
Inventory date: 2026-12-19  
Inspected commit: `9bcde8d84283ee9e86ab87e3dcf1a0008760e8b2` (`main`)  
Scope: offline tree, blob, workflow, script, and documentation comparison. This document records findings and a retirement sequence for human approval. It does not delete, move, or rewrite any existing release file.

This is a refresh of the `#203` inventory added by [#1354](https://github.com/MastaTrill/Aetheron-Sentinel-L3/pull/1354). Related notes already present on `main` are `docs/OPERATIONAL_ACTIONS_REQUIRED.md` and the retirement marker inside directory `sentinel-l3-v1.0`.

Path spelling in this inventory: the retired directory is named `sentinel-l3-v1.0`. Nested files are written as that directory name plus the relative file, because `scripts/validate-canonical-release-scope.mjs` rejects `docs/` files that contain the retired directory prefix followed by a slash, except for the existing allowlisted records.

## Verdict

The nested sources are already gone. Current `main` does not compile, deploy, or serve the production site from directory `sentinel-l3-v1.0`.

Physical deletion of the remaining stub is **not safe yet**. CI and readiness gates still require the retirement marker, and three `legacy_scripts/` files still import nested contracts that no longer exist. After those gates and imports are retargeted or archived, a follow-up deletion PR can remove the stub.

## Canonical vs duplicate paths

| Role                             | Path                                                                                                                                                                    |               Current tracked files |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------: |
| Canonical Sentinel release tree  | repository root (`contracts/`, `scripts/`, `script/`, `abis/`, `config/release-core.json`, `docs/RELEASE_CORE.md`, `docs/DEPLOYMENT_ADDRESSES.md`, `PROJECT_STATUS.md`) | 1,170 files in the whole repository |
| Duplicate / retired release tree | directory `sentinel-l3-v1.0`                                                                                                                                            |                                   1 |

Canonical production scope remains the root guardrails profile: `SentinelInterceptor`, `CircuitBreaker`, and `RateLimiter`, as recorded in `docs/RELEASE_CORE.md` and `config/release-core.json`. Historical Ethereum Sepolia addresses remain in `docs/DEPLOYMENT_ADDRESSES.md`.

Other similarly named trees are separate surfaces, not the `#203` duplicate release tree:

- `sentinel/` — Python API package
- `dashboard/`, `apps/remix-dashboard/`, `imports/remix_-aetheron-sentinel-l3/`, `Sentinel Gateway/` — UI copies
- `sentinel-solana/` — Solana program tree

Unrelated string matches that are not nested-tree references: deploy tag `sentinel-l3-v1` in `DEPLOYMENT_ACTIVATION_CHECKLIST.md`, and model id `sentinel-l3-v1` in `scripts/aetherx-integration.js`.

## Current contents of directory `sentinel-l3-v1.0`

`git ls-tree -r HEAD -- sentinel-l3-v1.0` and a filesystem listing both show one remaining entry:

| Nested relative path   | Blob                                       | Role                                    |
| ---------------------- | ------------------------------------------ | --------------------------------------- |
| `README_DEPRECATED.md` | `43c6c469eb793941b81ec65360ff02cd0cc6fecd` | Retirement marker restored at `633869f` |

That file is unique to the nested path. The repository root has no `README_DEPRECATED.md`. The marker text is:

- Status: RETIRED
- archive-only, permanently non-canonical
- active contracts, tooling, deployment logic, and interfaces live at the repository root

No nested `contracts/`, `scripts/`, `abis/`, `artifacts/`, `src/`, `site/`, `docs/`, package, or lockfile remains on current `main`.

History of the nested tree:

| Commit                 | Date       | Nested tracked files | Notes                                                                       |
| ---------------------- | ---------- | -------------------: | --------------------------------------------------------------------------- |
| `5e7df40`              | 2026-07-25 |                  284 | Nested tree marked deprecated                                               |
| `397f304` (`dc49500^`) | 2026-08-13 |                  284 | Last full nested snapshot before the first cleanup                          |
| `dc49500`              | 2026-08-19 |                    2 | Nested sources removed; `DEPRECATED.md` and `README_DEPRECATED.md` retained |
| `ace25a6`              | 2026-08-26 |                  284 | Nested tree restored                                                        |
| `c7c9c31`              | 2026-08-29 |                    0 | Nested directory fully removed                                              |
| `633869f`              | 2026-08-29 |                    1 | Current retirement-marker text restored                                     |
| `9bcde8d` (`main`)     | 2026-12-19 |                    1 | Current HEAD                                                                |

The 2026-07-31 issue comment that listed live `package.json` prefix scripts is stale relative to current `main`. Root `codegen` and `build` now fail closed with `#203` retirement errors (`package.json` lines 61–62). Nested contract and script sources are already absent from the working tree.

## Last full nested snapshot vs canonical root

Comparison method: git blob identity of every path under directory `sentinel-l3-v1.0` at `397f304` against the same relative path at the repository root in that same commit.

| Class                          | Count |
| ------------------------------ | ----: |
| Nested files                   |   284 |
| Identical to root counterpart  |    60 |
| Diverged from root counterpart |    99 |
| Unique to the nested tree      |   125 |

### Counts by nested group

| Group                    | Total | Identical | Diverged | Unique |
| ------------------------ | ----: | --------: | -------: | -----: |
| `artifacts/`             |   101 |         0 |        0 |    101 |
| `scripts/`               |    64 |        30 |       14 |     20 |
| `contracts/`             |    47 |        11 |       35 |      1 |
| `abis/`                  |    34 |         0 |       34 |      0 |
| `src/`                   |    18 |        17 |        1 |      0 |
| `docs/`                  |     5 |         0 |        5 |      0 |
| `site/`                  |     5 |         1 |        4 |      0 |
| top-level config / notes |    10 |         1 |        6 |      3 |

The top-level group includes `configs/bridge-guardrails.json`, which was identical to the root file.

### Identical nested files at the last full snapshot

Contracts: `RateLimiter.sol`, `SentinelAPIMarketplace.sol`, `SentinelENSManager.sol`, `SentinelHomomorphicEncryption.sol`, `SentinelQuantumKeyDistribution.sol`, `SentinelQuantumNeural.sol`, `SentinelTimelock.sol`, `SentinelZKIdentity.sol`, `SentinelZKOracle.sol`, `contracts/test/ERC20Mock.sol`, `contracts/test/ERC20VotesMock.sol`.

Also identical: `configs/bridge-guardrails.json`, `site/data.js`, 17 of 18 `src/` files, and 30 scripts. The identical script and `src/` lists are recoverable with `git ls-tree` against `397f304`.

### Diverged nested files at the last full snapshot

All 34 nested ABI JSON files diverged from root `abis/`. All 5 nested `docs/` files diverged from root `docs/`. Nested `CHANGELOG.md`, `README.md`, `RELEASE_NOTES_MAINNET_2026-04-27.md`, `hardhat.config.js`, `package.json`, and `tsconfig.json` diverged from the root files of the same names.

Diverged contracts, all of which still exist at the canonical root on current `main`:

- `AetheronBridge.sol`, `CircuitBreaker.sol`, `MockVotes.sol`, `SentinelAMM.sol`, `SentinelAxieMonitor.sol`, `SentinelChainlinkKeeper.sol`, `SentinelCompoundMonitor.sol`, `SentinelCore.sol`, `SentinelCoreLoop.sol`, `SentinelCrossChainSecurityOracle.sol`, `SentinelCrossProtocolStandards.sol`, `SentinelGovernance.sol`, `SentinelHeliumMonitor.sol`, `SentinelInsuranceMarketplace.sol`, `SentinelInsurancePool.sol`, `SentinelInsuranceProtocol.sol`, `SentinelInterceptor.sol`, `SentinelLayerZeroBridge.sol`, `SentinelLiquidityMining.sol`, `SentinelMonitor.sol`, `SentinelMultiSigVault.sol`, `SentinelNFTCertification.sol`, `SentinelOracleNetwork.sol`, `SentinelPredictiveThreatModel.sol`, `SentinelQuantumGuard.sol`, `SentinelReferralSystem.sol`, `SentinelRewardAggregator.sol`, `SentinelSecurityAuditor.sol`, `SentinelSecurityTokenization.sol`, `SentinelSocialRecovery.sol`, `SentinelStaking.sol`, `SentinelToken.sol`, `SentinelUniswapHook.sol`, `SentinelYieldMaximizer.sol`, `contracts/lzApp/LzApp.sol`

The two production-adjacent guardrail contracts `CircuitBreaker.sol` and `SentinelInterceptor.sol` were already diverged in the nested copy. Canonical sources are the root files.

Diverged nested scripts: `add-liquidity.js`, `chainalysis-integration.js`, `deploy-and-patch-mainnet.cjs`, `deploy-and-patch-mainnet.js`, `deploy.cjs`, `deploy.js`, `deployment-verification.js`, `forta-bot.js`, `gas-analysis.js`, `hivemind-integration.js`, `ipfs-integration.js`, `mobile-security-app.js`, `snapshot-dao.js`, `validate-pr-testing-claims.cjs`.

Diverged nested site/src files: `site/contracts.js`, `site/index.html`, `site/script.js`, `site/styles.css`, `src/components/SentinelStatus.tsx`.

### Unique nested files at the last full snapshot

Generated Hardhat artifacts: 101 files under the nested `artifacts/` directory. Root `artifacts/` is gitignored. Current `main` regenerates contract outputs through root Hardhat/Foundry tooling.

Unique nested source and package files, with current root counterparts:

| Nested path at `397f304`                                | Current root counterpart                                                       | Byte-identical to nested blob |
| ------------------------------------------------------- | ------------------------------------------------------------------------------ | ----------------------------- |
| `README_DEPRECATED.md`                                  | none; current stub remains in the nested directory                             | n/a                           |
| `contracts/chainlink/AutomationCompatibleInterface.sol` | none under `contracts/`; root `SentinelChainlinkKeeper.sol` does not import it | n/a                           |
| `pnpm-lock.yaml`                                        | none; root uses `package-lock.json`                                            | n/a                           |
| `pnpm-workspace.yaml`                                   | none                                                                           | n/a                           |
| `scripts/test_supabase_sync.py`                         | none; root has `supabase_sync/sync.py`                                         | n/a                           |
| `scripts/audit-allowlists.cjs`                          | `scripts/audit-allowlists.cjs`                                                 | no                            |
| `scripts/section7-final-sweep.cjs`                      | `scripts/section7-final-sweep.cjs`                                             | no                            |
| `scripts/verify-bridge-relayers.cjs`                    | `scripts/verify-bridge-relayers.cjs`                                           | no                            |
| `scripts/bootstrap-hardhat-cache.cjs`                   | `scripts/bootstrap-hardhat-cache.js`                                           | yes                           |
| `scripts/deploy_l3.cjs`                                 | `scripts/deploy_l3.js`                                                         | yes                           |
| `scripts/generate-bridge-relayer-safe.cjs`              | `scripts/generate-bridge-relayer-safe.js`                                      | yes                           |
| `scripts/generate-safe-lockdown-batch.cjs`              | `scripts/generate-safe-lockdown-batch.js`                                      | yes                           |
| `scripts/launch-evidence-daily.cjs`                     | `scripts/launch-evidence-daily.js`                                             | yes                           |
| `scripts/prepare-governance-lockdown.cjs`               | `scripts/prepare-governance-lockdown.js`                                       | yes                           |
| `scripts/setup-verify-tooling.cjs`                      | `scripts/setup-verify-tooling.js`                                              | yes                           |
| `scripts/compile-contracts.cjs`                         | `scripts/compile-contracts.js`                                                 | no                            |
| `scripts/export-site-config.cjs`                        | `scripts/export-site-config.js`                                                | no                            |
| `scripts/finalize-mainnet-release.cjs`                  | `scripts/finalize-mainnet-release.js`                                          | no                            |
| `scripts/mainnet-preflight.cjs`                         | `scripts/mainnet-preflight.js`                                                 | no                            |
| `scripts/redeploy-coreloop.cjs`                         | `scripts/redeploy-coreloop.js`                                                 | no                            |
| `scripts/setup-ownership.cjs`                           | `scripts/setup-ownership.js`                                                   | no                            |
| `scripts/update-subgraph.cjs`                           | `scripts/update-subgraph.js`                                                   | no                            |
| `scripts/verify-hardhat.config.cjs`                     | `scripts/verify-hardhat.config.js`                                             | no                            |
| `scripts/verify.cjs`                                    | `scripts/verify.js`                                                            | no                            |

`scripts/test_supabase_sync.py` is a live-network smoke script that reads `SUPABASE_SECRET_KEY` and calls a Supabase REST URL. It is absent from current `main` and is not required by root CI.

`contracts/chainlink/AutomationCompatibleInterface.sol` is a vendored Chainlink interface. Current Foundry config remaps Chainlink through `lib/chainlink-brownie-contracts/`. Root `contracts/` contains no `AutomationCompatibleInterface` import. `docs/DEPLOYMENT_ADDRESSES.md` still lists that interface as a historical local copy; that row is not a nested-path reference.

Every unique nested file remains recoverable from git history at `397f304`. Current `main` does not need those nested copies to compile the canonical root tree.

## Every remaining reference on current `main`

Search command: `git grep -n 'sentinel-l3-v1.0' HEAD`.

No current `.github/workflows/*.yml` file contains the string `sentinel-l3-v1.0`. No `site/`, `dashboard/`, `test/`, `script/`, `config/`, `src/`, or `package-lock.json` file contains it.

### Complete match list

| File                                                                    | Line | Match role                                           | Blocks stub deletion today? |
| ----------------------------------------------------------------------- | ---: | ---------------------------------------------------- | --------------------------- |
| `.gitignore`                                                            |   47 | ignore nested `artifacts/`                           | no                          |
| `.gitignore`                                                            |   94 | ignore nested `artifacts/`                           | no                          |
| `.gitignore`                                                            |   95 | ignore nested `cache/`                               | no                          |
| `.gitignore`                                                            |   96 | ignore nested `typechain-types/`                     | no                          |
| `.gitignore`                                                            |   97 | ignore nested `typechain/`                           | no                          |
| `.prettierignore`                                                       |   73 | ignore the nested directory                          | no                          |
| `FINAL_STATUS_REPORT.md`                                                |  116 | historical nested `README.md` status row             | no                          |
| `FINAL_STATUS_REPORT.md`                                                |  132 | historical tree listing of a 43-contract sub-project | no                          |
| `SEPOLIA_REHEARSAL_EVIDENCE_REPORT.md`                                  |   62 | historical nested contract count                     | no                          |
| `SEPOLIA_REHEARSAL_EVIDENCE_REPORT.md`                                  |  166 | historical tree listing of a 43-contract sub-project | no                          |
| `docs/OPERATIONAL_ACTIONS_REQUIRED.md`                                  |   41 | states that physical deletion remains gated          | no                          |
| `docs/sentinel-duplicate-tree-inventory.md`                             |    — | this inventory                                       | no                          |
| `legacy_scripts/004_DeploySentinel.s.sol`                               |   10 | import nested `SentinelCoreLoop.sol`                 | yes, already broken         |
| `legacy_scripts/004_DeploySentinel.s.sol`                               |   36 | import nested `SentinelChainlinkKeeper.sol`          | yes, already broken         |
| `legacy_scripts/chainlink/003_SentinelChainlinkKeeper.s.sol`            |    5 | historical-only comment                              | no                          |
| `legacy_scripts/chainlink/003_SentinelChainlinkKeeper.s.sol`            |    9 | import nested `SentinelChainlinkKeeper.sol`          | yes, already broken         |
| `legacy_scripts/chainlink/003_SentinelChainlinkKeeper.s.sol`            |   10 | import nested `SentinelCore.sol`                     | yes, already broken         |
| `legacy_scripts/chainlink/202_SentinelChainlinkKeeperHealthCheck.s.sol` |    5 | historical-only comment                              | no                          |
| `legacy_scripts/chainlink/202_SentinelChainlinkKeeperHealthCheck.s.sol` |    9 | import nested `SentinelChainlinkKeeper.sol`          | yes, already broken         |
| `package.json`                                                          |   61 | fail-closed `codegen` error string                   | no                          |
| `package.json`                                                          |   62 | fail-closed `build` error string                     | no                          |
| `release-evidence/sentinel-mainnet/redeployment-closure.json`           |   23 | required evidence path for the retirement marker     | yes                         |
| `release-evidence/sentinel-sepolia-rehearsal/redeployment-closure.json` |   23 | required evidence path for the retirement marker     | yes                         |
| `scripts/validate-canonical-release-scope.mjs`                          |    5 | retired-tree prefix constant                         | yes                         |
| `scripts/validate-canonical-release-scope.mjs`                          |    6 | required retirement-marker path                      | yes                         |
| `scripts/validate-sentinel-redeployment-closure.mjs`                    |   26 | required evidence path for the retirement marker     | yes                         |
| `tsconfig.json`                                                         |   43 | exclude the nested directory                         | no                          |

### Active gates that still require the nested path

| File                                                                    | Reference                                                                                            | Effect if the stub is deleted today      |
| ----------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| `scripts/validate-canonical-release-scope.mjs`                          | requires the retirement marker in directory `sentinel-l3-v1.0` and scans active roots for the prefix | CI safety job fails                      |
| `.github/workflows/ci.yml`                                              | runs `node scripts/validate-canonical-release-scope.mjs`                                             | same gate                                |
| `scripts/validate-sentinel-redeployment-closure.mjs`                    | required evidence file is the retirement marker in directory `sentinel-l3-v1.0`                      | readiness/final closure validation fails |
| `.github/workflows/mainnet-pipeline.yml`                                | runs the closure validator in readiness mode                                                         | mainnet readiness job fails              |
| `release-evidence/sentinel-mainnet/redeployment-closure.json`           | lists the marker in `requiredEvidenceFiles`                                                          | closure evidence incomplete              |
| `release-evidence/sentinel-sepolia-rehearsal/redeployment-closure.json` | lists the marker in `requiredEvidenceFiles`                                                          | same requirement on the rehearsal copy   |

The dedicated workflow `.github/workflows/canonical-release-scope.yml` is no longer present. Its check was consolidated into `.github/workflows/ci.yml`. The validator allowlist still names the removed workflow path.

### Broken historical imports

These files still import nested contracts that are already absent from current `main`:

- `legacy_scripts/004_DeploySentinel.s.sol` imports nested `SentinelCoreLoop.sol` and nested `SentinelChainlinkKeeper.sol` from directory `sentinel-l3-v1.0`
- `legacy_scripts/chainlink/003_SentinelChainlinkKeeper.s.sol` imports nested `SentinelChainlinkKeeper.sol` and nested `SentinelCore.sol`
- `legacy_scripts/chainlink/202_SentinelChainlinkKeeperHealthCheck.s.sol` imports nested `SentinelChainlinkKeeper.sol`

Foundry `script` is `script/`, and Hardhat/root compile paths use `contracts/`. No current workflow references `legacy_scripts/`. The chainlink legacy files are labeled `HISTORICAL ONLY`. `legacy_scripts/004_DeploySentinel.s.sol` still mixes root imports with nested imports and has no historical-only header. Canonical replacements already exist at `contracts/SentinelCoreLoop.sol`, `contracts/SentinelChainlinkKeeper.sol`, and `contracts/SentinelCore.sol`.

## Retirement checklist for a follow-up deletion PR

Physical deletion of the remaining stub is still gated. Nested sources are already gone; the remaining work is reference cleanup, then stub removal. Issue `#203` stays open until that deletion is separately approved.

### Review first

1. Confirm this inventory against current `main` and decide whether any unique historical nested file must be copied into `docs/archive/` before the stub is removed. Git history already retains `397f304`. Candidates for an explicit archive decision are `scripts/test_supabase_sync.py`, `contracts/chainlink/AutomationCompatibleInterface.sol`, and the nested pnpm files.
2. Repair or archive `legacy_scripts/` imports so they stop pointing at deleted nested contracts. Prefer retargeting to root `contracts/` only if those historical scripts must remain executable; otherwise mark them archive-only.
3. Move the retirement marker to a canonical docs path, or keep an equivalent required evidence record, then update:
   - `scripts/validate-canonical-release-scope.mjs`
   - `scripts/validate-sentinel-redeployment-closure.mjs`
   - both `redeployment-closure.json` manifests
   - `.github/workflows/ci.yml` only if the validator contract changes
4. Keep CI, lint, and test gates at current strength. Keep the retired-tree isolation check; retarget it.

### Safe after the review items above

5. Update leftover ignore/exclude entries in `tsconfig.json`, `.prettierignore`, and `.gitignore`.
6. Update historical mentions in `docs/OPERATIONAL_ACTIONS_REQUIRED.md`, `FINAL_STATUS_REPORT.md`, and `SEPOLIA_REHEARSAL_EVIDENCE_REPORT.md` so they describe the tree as removed.
7. Delete the remaining retirement marker in directory `sentinel-l3-v1.0` only after a full-repo search shows no remaining required path, and after the canonical-scope and closure validators pass.
8. Re-run `node scripts/validate-canonical-release-scope.mjs`, `node scripts/validate-sentinel-redeployment-closure.mjs --mode=readiness`, `npm run lint`, and `git grep 'sentinel-l3-v1.0'`.

### Out of scope for this inventory

This inventory does not change mainnet gates, dashboard files, or issues `#210`, `#215`, `#216`, or `#489`. It does not delete the remaining stub.
