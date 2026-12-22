#!/usr/bin/env python3
"""SplitStage — AI short-drama revenue splitting on Stellar testnet.

One incoming payment (e.g. a merchant placement fee) is split to the whole
crew in a single Stellar transaction: director / writer / editor / actor
each get their agreed percentage, atomically, with an on-chain receipt.

Usage:
    python splitstage.py demo            # create testnet accounts + run a split
    python splitstage.py split 100       # split 100 XLM using saved accounts
"""
import json
import os
import sys
import urllib.request

from stellar_sdk import Asset, Keypair, Network, Server, TransactionBuilder

HORIZON = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"
SECRETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".secrets.json")

# Default crew shares for a short-drama episode (must sum to 100)
CREW = [
    ("director", 40),
    ("writer", 30),
    ("editor", 20),
    ("actor", 10),
]


def calc_split(total: float, crew=CREW):
    """Return [(role, amount_str)] with 7-decimal Stellar precision."""
    assert sum(p for _, p in crew) == 100, "shares must sum to 100"
    out, assigned = [], 0.0
    for i, (role, pct) in enumerate(crew):
        if i == len(crew) - 1:
            amt = round(total - assigned, 7)
        else:
            amt = round(total * pct / 100, 7)
            assigned += amt
        out.append((role, f"{amt:.7f}"))
    return out


def fund(public_key: str):
    url = f"{FRIENDBOT}/?addr={public_key}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 SplitStage/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def load_or_create_accounts():
    if os.path.exists(SECRETS):
        with open(SECRETS) as f:
            return json.load(f)
    accounts = {}
    for role in ["producer"] + [r for r, _ in CREW]:
        kp = Keypair.random()
        fund(kp.public_key)
        accounts[role] = {"public": kp.public_key, "secret": kp.secret}
        print(f"created+funded {role}: {kp.public_key}")
    with open(SECRETS, "w") as f:
        json.dump(accounts, f, indent=2)
    os.chmod(SECRETS, 0o600)
    return accounts


def run_split(total: float, memo: str = "EP01 merchant placement split"):
    accounts = load_or_create_accounts()
    server = Server(HORIZON)
    producer = Keypair.from_secret(accounts["producer"]["secret"])
    source = server.load_account(producer.public_key)

    builder = TransactionBuilder(
        source_account=source,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=1000,
    ).add_text_memo(memo[:28])

    parts = calc_split(total)
    for role, amount in parts:
        builder.append_payment_op(
            destination=accounts[role]["public"],
            asset=Asset.native(),
            amount=amount,
        )
        print(f"  {role}: {amount} XLM -> {accounts[role]['public']}")

    tx = builder.set_timeout(180).build()
    tx.sign(producer)
    resp = server.submit_transaction(tx)
    print(f"TX HASH: {resp['hash']}")
    print(f"Explorer: https://stellar.expert/explorer/testnet/tx/{resp['hash']}")
    return resp["hash"], parts, accounts


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    total = float(sys.argv[2]) if len(sys.argv) > 2 else 100.0
    print(f"Splitting {total} XLM to crew {CREW} on Stellar testnet...")
    run_split(total)
