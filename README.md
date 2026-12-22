# SplitStage — AI Short-Drama Revenue Splitting on Stellar

**DoraHacks Stellar Hacks entry** · Deadline 2026-12-30 04:00 (Beijing) · Prize pool $10,000

## Problem
AI short-drama crews (director, writer, editor, actor) earn from merchant
placements and platform revenue, but splitting one payment across the crew
means manual transfers, screenshots, and disputes over who got what.

## Solution
SplitStage splits one incoming payment to the whole crew **in a single
Stellar transaction** — multiple payment operations, agreed percentages,
atomic execution, and a permanent on-chain receipt everyone can verify.

Default crew shares: director 40% · writer 30% · editor 20% · actor 10%
(configurable in `CREW`).

## Verified on Stellar testnet ✅
A real split transaction was executed and confirmed on Horizon:

- **TX hash:** `3596d2a6bd9e982652f16fc406935aef56a1d18a8f1145d880eacb925103ba64`
- **Explorer:** https://stellar.expert/explorer/testnet/tx/3596d2a6bd9e982652f16fc406935aef56a1d18a8f1145d880eacb925103ba64
- **Split:** 100 XLM → director 40 / writer 30 / editor 20 / actor 10,
  memo `EP01 merchant placement split`, 4 payment operations in 1 transaction
- Producer account: `GCY43WNPKVRTAMMF4L27GYSJHOH2L3BLCGIE4CFVE4QRTQDWLZ42EQZD`

## How to run
```bash
python3 -m venv .venv
.venv/bin/pip install stellar-sdk
.venv/bin/python test_splitstage.py     # unit tests for split math
.venv/bin/python splitstage.py demo 100 # create+fund testnet accounts, split 100 XLM
.venv/bin/python splitstage.py split 50 # split again with saved accounts
```
First run creates producer + crew testnet accounts and funds them via
Friendbot. Secrets are stored locally in `.secrets.json` (chmod 600,
git-ignored, testnet only — never use for mainnet funds).

## Demo
- **`demo.html`** — interactive web demo, no server needed: open it in any
  browser, enter total revenue and crew percentages, and see each role's
  payout plus the verified on-chain receipt link above.
- **`demo.mp4`** — 50-second subtitled demo video: the problem, share
  setup, a real `splitstage.py demo 100` run, the confirmed testnet
  transaction, and how anyone verifies the receipt on stellar.expert.
- `make_demo_video.py` — regenerates `demo.mp4` (PIL + ffmpeg).

## Files
- `splitstage.py` — the whole app (split math, account setup, transaction)
- `test_splitstage.py` — unit tests (split sums, odd amounts)
- `demo.html` / `demo.mp4` — web demo and demo video
- `requirements.txt` — stellar-sdk

## Roadmap
- USDC stablecoin splits (trustlines) for real merchant fees
- Per-episode split templates + web dashboard for crews
- Soroban contract escrow: release split only when episode is delivered
