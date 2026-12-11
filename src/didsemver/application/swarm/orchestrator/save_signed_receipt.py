from __future__ import annotations

import json
from pathlib import Path

from didsemver.adapters.security.signing import sign_text
from didsemver.application.swarm.orchestrator.receipts_dir import _receipts_dir
from didsemver.application.swarm.orchestrator.subagent_receipt import SubagentReceipt


def _save_signed_receipt(log_root: Path, receipt: SubagentReceipt) -> SubagentReceipt:
    unsigned = receipt.model_dump(exclude={"key_id", "signature"})
    kid, sig = sign_text(log_root, json.dumps(unsigned, sort_keys=True))
    receipt.key_id, receipt.signature = kid, sig
    (_receipts_dir(log_root) / f"{receipt.subagent_id}.json").write_text(
        receipt.model_dump_json(indent=2) + "\n",
        encoding="utf-8",
    )
    return receipt
