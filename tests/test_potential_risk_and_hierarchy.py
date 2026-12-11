"""Tests for Potential Risk integration and Hierarchical/Nested 03_DOMAIN_TOPOLOGY."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from didsemver.application.diagnostics import compute_blast_radius, doctor_governance
from didsemver.application.doc_generator import generate_all_docs
from didsemver.application.generator import (
    add_feature,
    add_rule,
    deprecate_feature,
    list_features,
    remove_feature,
    scaffold_governance,
)
from didsemver.application.swarm.orchestrator import run_isolated_subagent
from didsemver.domain.compiler import compile_and_bump, validate_governance
from didsemver.domain.models import Stage


class TestPotentialRiskAndHierarchy(unittest.TestCase):
    def test_potential_risk_validation_blast_radius_and_docs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scaffold_governance(root, profile="web-api")
            add_feature(root, "PAYMENTS")

            # 1. Unmitigated HIGH risk rule -> must fail at 0x02-ALP with RISK_UNMITIGATED
            sp = root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_PAYMENTS" / "EXTRA.md"
            sp.write_text(
                "---\nmodule: PAYMENTS_RISK\nversion_weight: MINOR\nenforcement_stage: "
                "0x02-ALP\nsemantic_label: feat\n---\n\n"
                "## [RULE: PAY-09.1] Unmitigated High Risk\n"
                "```yaml didsemver\n"
                'target: "Charge card"\n'
                'potential_risk: "HIGH: Double charge race condition"\n'
                "```\n",
                encoding="utf-8",
            )
            snap_alp = validate_governance(root, target_stage=Stage.ALP)
            self.assertIn("RISK_UNMITIGATED", [v.code for v in snap_alp.violations])

            # 2. Invalid risk level -> must fail at 0x00-DRF with RISK_INVALID_LEVEL
            sp.write_text(
                "---\nmodule: PAYMENTS_RISK\nversion_weight: MINOR\nenforcement_stage: "
                "0x02-ALP\nsemantic_label: feat\n---\n\n"
                "## [RULE: PAY-09.1] Invalid Risk\n"
                "```yaml didsemver\n"
                'target: "Charge card"\n'
                "potential_risk:\n"
                "  level: EXTREME\n"
                '  summary: "Unknown"\n'
                "```\n",
                encoding="utf-8",
            )
            snap_drf = validate_governance(root, target_stage=Stage.DRF)
            self.assertIn("RISK_INVALID_LEVEL", [v.code for v in snap_drf.violations])

            # 3. Mitigated CRITICAL risk with depends -> passes DRF & ALP, surfaces in docs
            sp.write_text(
                "---\nmodule: PAYMENTS_RISK\nversion_weight: MINOR\nenforcement_stage: "
                "0x02-ALP\nsemantic_label: feat\n---\n\n"
                "## [RULE: PAY-09.1] Mitigated Critical Risk\n"
                "```yaml didsemver\n"
                'target: "Charge card"\n'
                "depends: [SEC-01.1]\n"
                "potential_risk:\n"
                "  level: CRITICAL\n"
                '  summary: "Idempotency key replay"\n'
                '  mitigation: "Enforce atomic idempotency lock in Redis"\n'
                'constraint: "Require idempotency key on all POST /charge calls"\n'
                "```\n",
                encoding="utf-8",
            )
            snap_ok = validate_governance(root, target_stage=Stage.ALP)
            self.assertNotIn("RISK_UNMITIGATED", [v.code for v in snap_ok.violations])
            self.assertNotIn("RISK_INVALID_LEVEL", [v.code for v in snap_ok.violations])

            blast = compute_blast_radius(root, "SEC-01.1")
            self.assertGreaterEqual(blast["high_risk_impacted_count"], 1)
            pay_item = next(i for i in blast["impacted"] if i["rule_id"] == "PAY-09.1")
            self.assertEqual(pay_item["potential_risks"][0]["level"], "CRITICAL")

            compile_and_bump(root)
            generate_all_docs(root)
            arch = (root / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
            self.assertIn("[Risk: CRITICAL]", arch)

    def test_hierarchical_nested_topology_lifecycle_and_swarm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scaffold_governance(root, profile="generic")

            # Nested modules without forcing flat FEAT_* at top level
            add_feature(root, "platform/auth/oauth")
            add_feature(root, "commerce/checkout")

            # Nested subfolder inside a feature module (owned by platform/auth/oauth)
            sub_md = (
                root / ".agent-gov/03_DOMAIN_TOPOLOGY/platform/auth/oauth/sub/TOKEN.md"
            )
            sub_md.parent.mkdir(parents=True, exist_ok=True)
            sub_md.write_text(
                "---\nmodule: OAUTH_TOKEN\nversion_weight: MINOR\nenforcement_stage: "
                "0x00-DRF\nsemantic_label: feat\n---\n\n"
                "## [RULE: OAU-02.1] Token TTL\n"
                "```yaml didsemver\n"
                'target: "Short-lived JWT"\n'
                'constraint: "Expire access tokens in 15m"\n'
                "```\n",
                encoding="utf-8",
            )

            feats = {f["feature"]: f for f in list_features(root)}
            self.assertIn("platform/auth/oauth", feats)
            self.assertIn("commerce/checkout", feats)
            self.assertGreaterEqual(feats["platform/auth/oauth"]["rules_count"], 2)

            # add_rule by nested path and by unambiguous leaf name
            r_res = add_rule(
                root, "platform/auth/oauth", "OAU-03.1", "PKCE Required",
                potential_risk="HIGH: Auth code interception",
            )
            self.assertTrue(r_res["ok"])

            # Doctor baseline reset on nested feature
            doc = doctor_governance(root, reset_baseline_feature="platform/auth/oauth")
            self.assertTrue(any("platform/auth/oauth" in r for r in doc["repaired"]))

            # Subagent capsule & receipt on nested feature (must not fail on '/' in feature key)
            rec = run_isolated_subagent(root, "platform/auth/oauth", role="feature-implementer")
            self.assertEqual(rec.status, "COMPLETED")
            self.assertTrue(rec.signature)

            # Deprecate & remove nested feature cleanly
            dep = deprecate_feature(root, "commerce/checkout")
            self.assertTrue(dep["ok"])
            rem = remove_feature(root, "commerce/checkout", archive=True)
            self.assertTrue(rem["ok"])
            self.assertNotIn("commerce/checkout", {f["feature"] for f in list_features(root)})


if __name__ == "__main__":
    unittest.main()
