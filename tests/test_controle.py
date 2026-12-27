"""Contrôle GitHub et règle de main — le workflow et le ruleset versionnés se répondent (L1-21)."""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github/workflows/controle.yml"
REGLE = ROOT / "setup/github/regle-main.json"


class ControleTest(unittest.TestCase):
    """Le nom du contrôle exigé est celui de la tâche du workflow ; les actions sont épinglées."""

    def test_tache_controle(self):
        texte = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(texte, r"(?m)^jobs:\n  controle:$")
        self.assertIn("pull_request", texte)

    def test_actions_epinglees(self):
        uses = re.findall(r"uses:\s*(\S+)", WORKFLOW.read_text(encoding="utf-8"))
        self.assertTrue(uses)
        for u in uses:
            self.assertRegex(u, r"@[0-9a-f]{40}$")

    def test_documents_seuls(self):
        """La condition du workflow saute make check pour des .md seuls, jamais pour du code ni sans parent (D431)."""
        condition = re.search(r"if (\[ .*?\.md'); then", WORKFLOW.read_text(encoding="utf-8"), re.S).group(1)
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "GITHUB_WORKSPACE": d, "GITHUB_EVENT_NAME": "pull_request"}
            for cle in [c for c in env if c.startswith("GIT_")]:
                del env[cle]

            def commit(*fichiers):
                for nom in fichiers:
                    f = Path(d, nom)
                    f.parent.mkdir(exist_ok=True)
                    f.write_text(f.read_text() + "x" if f.exists() else "x")
                subprocess.run(["git", "add", "-A"], cwd=d, env=env, check=True)
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                                "commit", "-qm", "t"], cwd=d, env=env, check=True)

            def saute(**extra):
                return subprocess.run(["bash", "-c", condition], cwd=d, env={**env, **extra},
                                      capture_output=True).returncode == 0

            subprocess.run(["git", "init", "-q"], cwd=d, env=env, check=True)
            commit("a.py", "lisez.md")
            self.assertFalse(saute(), "sans parent")
            commit("lisez.md", "docs/Périmètre — 1.0.md")
            self.assertTrue(saute(), "documents seuls")
            self.assertFalse(saute(GITHUB_EVENT_NAME="workflow_dispatch"), "lancement à la main")
            commit("lisez.md", "a.py")
            self.assertFalse(saute(), "document et code")

    def test_ruleset(self):
        regle = json.loads(REGLE.read_text(encoding="utf-8"))
        self.assertEqual(len(regle["rules"]), 1)
        rule = regle["rules"][0]
        self.assertEqual(rule["type"], "required_status_checks")
        self.assertEqual([c["context"] for c in rule["parameters"]["required_status_checks"]], ["controle"])
        self.assertFalse(rule["parameters"]["strict_required_status_checks_policy"])
        self.assertEqual(regle["bypass_actors"], [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request"}])
        self.assertEqual(regle["conditions"]["ref_name"]["include"], ["~DEFAULT_BRANCH"])


if __name__ == "__main__":
    unittest.main()
