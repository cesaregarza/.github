from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ACTION_DIR = ROOT / "actions"


class SharedActionTests(unittest.TestCase):
    def test_deployment_gate_actions_have_threat_models(self) -> None:
        for name in {
            "agent-workloads-identity-digest-drift-gate",
            "agent-control-plane-registry-compat-gate",
        }:
            readme = _readme(name)

            self.assertIn("## Threat Model", readme)
            self.assertIn("Do not use `@main`", readme)
            self.assertIn("must never receive repository secrets", readme)
            self.assertIn("cesaregarza/.github/actions/", readme)

    def test_identity_drift_gate_fetches_only_scoped_sops_key(self) -> None:
        action = _action("agent-workloads-identity-digest-drift-gate")

        self.assertNotIn("${{ secrets.", action)
        self.assertNotIn("secrets-json", action)
        self.assertNotIn("@main", action)
        self.assertIn("sops-drift-gate-decrypt", action)
        self.assertIn("SOPS_DRIFT_GATE_AGE_KEY", action)
        self.assertIn("SOPS_AGE_KEY", action)
        self.assertIn("scripts/check_agent_workloads_identity_digests.py", action)
        self.assertIn(
            "Broker response must contain exactly SOPS_DRIFT_GATE_AGE_KEY",
            action,
        )

    def test_registry_compat_gate_fetches_only_mandate_read_token(self) -> None:
        action = _action("agent-control-plane-registry-compat-gate")

        self.assertNotIn("${{ secrets.", action)
        self.assertNotIn("secrets-json", action)
        self.assertNotIn("@main", action)
        self.assertIn("mandate-contracts-read", action)
        self.assertIn("MANDATE_CONTRACTS_READ_TOKEN", action)
        self.assertIn(
            "scripts/check_agent_control_plane_registry_compat.py --print-target-revision",
            action,
        )
        self.assertIn(
            "Broker response must contain exactly MANDATE_CONTRACTS_READ_TOKEN",
            action,
        )

    def test_readme_tells_consumers_to_pin_actions(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")

        self.assertIn("@<pinned-sha>", readme)
        self.assertNotRegex(
            readme,
            re.compile(r"cesaregarza/\\.github/actions/[^\\s`]+@main"),
        )


def _action(name: str) -> str:
    return (ACTION_DIR / name / "action.yml").read_text(encoding="utf-8")


def _readme(name: str) -> str:
    return (ACTION_DIR / name / "README.md").read_text(encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
