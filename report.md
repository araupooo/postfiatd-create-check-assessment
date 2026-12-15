# Postfiatd CreateCheck Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/CreateCheck.cpp` L31-L67 preflight: check to self `temREDUNDANT` L33-L38; SendMax illegal/non-positive `temBAD_AMOUNT` L41-L48; bad currency `temBAD_CURRENCY` L50-L54; expiration 0 `temBAD_EXPIRATION` L57-L64.
- CreateCheck.cpp L69-L155 preclaim: destination missing `tecNO_DST` L73-L78; disallow-incoming-check `tecNO_PERMISSION` under featureDisallowIncoming L82-L85; pseudo-account destination `tecNO_PERMISSION` (not amendment-gated, comment L87-L92); RequireDestTag without tag `tecDST_TAG_NEEDED` L94-L100; IOU freeze checks — global freeze, source line freeze, destination line freeze `tecFROZEN` L102-L148, with explicit allowance for currencies the creator has no trustline to yet; already expired `tecEXPIRED` L150-L153.
- CreateCheck.cpp L157-L237 doApply: account missing `tefINTERNAL`; reserve ownerCount+1 vs prior balance `tecINSUFFICIENT_RESERVE`; check keylet from account+seq/ticket value; fields incl. tags/invoice/expiration; inserted into destination owner dir and creator owner dir (`tecDIR_FULL`); creator owner count +1. Funds are NOT escrowed at creation.

## Findings
- F1 (medium): checks are unsecured promises — no funds move or lock at creation; cashing can fail later if balance drops. Recipients must not treat a check as payment.
- F2 (low): creating a check for an IOU the creator does not hold (no trustline) is explicitly allowed; only freeze state is checked.
- F3 (low): pseudo-accounts cannot receive checks (tecNO_PERMISSION) — AMM/vault destinations are rejected.
- F4 (info): each check costs creator one owner-count reserve step; modelled 45 checks on 100000 drops.
- F5 (low): disallow-incoming is amendment-gated (featureDisallowIncoming); pseudo-account rejection is not.

## Claim-to-evidence index
- Preflight shape: [source-derived] CreateCheck.cpp#L31-L67; cases check-to-self, sendmax-zero, sendmax-negative, sendmax-illegal, bad-currency, expiration-zero, preflight-ok.
- Destination gates: [source-derived] CreateCheck.cpp#L69-L100; cases dst-missing, disallow-incoming-check, pseudo-account-dst, dst-tag-needed, dst-tag-present.
- Freeze gates: [source-derived] CreateCheck.cpp#L102-L148; cases global-frozen, src-line-frozen, dst-line-frozen, no-trustline-yet-allowed.
- Expiry: [source-derived] CreateCheck.cpp#L150-L153; case already-expired.
- Reserve/apply: [source-derived] CreateCheck.cpp#L157-L237; cases reserve-short, reserve-exact, preclaim-ok.
- Account deletion interaction: [source-derived] deleted destination `tecNO_DST` L73-L78; case account-deletion-dst-gone. [unsupported] live deleted-destination state.
- Resource exhaustion: [modelled] reserve-bounded check count; cases resource-exhaustion-1000-checks, resource-exhaustion-balance-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/createcheck.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
