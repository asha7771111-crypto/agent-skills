"""Offline unit tests for all Agent Skills and their helper scripts."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load(rel_path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestAgentSkills(unittest.TestCase):
    def test_all_skill_md_have_valid_frontmatter(self) -> None:
        skill_files = sorted((REPO_ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(skill_files), 3)
        for sf in skill_files:
            text = sf.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{sf} missing YAML frontmatter")
            header = text.split("---\n", 2)[1]
            self.assertIn("name:", header)
            self.assertIn("description:", header)

    def test_repo_launch_kit_audit_repo(self) -> None:
        mod = _load("skills/repo-launch-kit/scripts/audit_repo.py", "audit_repo")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Demo\n![demo](demo.png)\n```bash\necho hi\n```\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT", encoding="utf-8")
            (root / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
            (root / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_demo.py").write_text("assert True\n", encoding="utf-8")

            report = mod.audit_repo(root)
            self.assertEqual(report["score"], 100)
            self.assertEqual(report["grade"], "A")
            self.assertEqual(report["secret_hits"], [])

            # Injecting a secret drops SEC-01
            (root / "leak.env").write_text("TOKEN=ghp_1234567890abcdefghijklmnop\n", encoding="utf-8")
            leaky = mod.audit_repo(root)
            self.assertEqual(leaky["score"], 85)
            self.assertEqual(len(leaky["secret_hits"]), 1)

    def test_visual_prompt_pipeline_validator(self) -> None:
        mod = _load("skills/visual-prompt-pipeline/scripts/validate_prompt_pack.py", "validate_prompt_pack")
        good_pack = {
            "anchor": "Matte black over-ear wireless headphones with brushed anodized aluminum yoke and subtle champagne trim.",
            "stages": [
                {
                    "name": "studio-render",
                    "prompt": "Commercial product photo of matte black headphones, 85mm macro lens f/8, diffused overhead key light with crisp rim light, no text, aspect ratio 1:1.",
                }
            ],
        }
        res = mod.validate_pack(good_pack)
        self.assertTrue(res["ok"])
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["warnings"], [])

        bad_pack = {
            "anchor": "short",
            "stages": [{"name": "bad", "prompt": "4k masterpiece beautiful lighting cool headphones"}],
        }
        bad_res = mod.validate_pack(bad_pack)
        self.assertFalse(bad_res["ok"])
        self.assertGreaterEqual(len(bad_res["errors"]), 2)
        self.assertGreaterEqual(len(bad_res["warnings"]), 2)

    def test_explainer_video_storyboard_pacing_check(self) -> None:
        mod = _load("skills/explainer-video-storyboard/scripts/pacing_check.py", "pacing_check")
        md = (
            "# 为什么咖啡店越来越卷\n\n"
            "## 开场钩子\n"
            "> 画面字：9块9背后的成本账\n"
            "你有没有想过，一杯卖九块九的咖啡到底是怎么赚钱的？\n\n"
            "## 成本拆解\n"
            "> On-screen: Beans + Milk + Rent\n"
            "Let us break down the exact unit economics of a single cup of coffee in ten seconds.\n"
        )
        scenes = mod.parse_markdown_scenes(md)
        self.assertEqual(len(scenes), 2)
        board = mod.build_storyboard(scenes, fps=30)
        self.assertEqual(board["sceneCount"], 2)
        self.assertEqual(board["scenes"][0]["startFrame"], 0)
        self.assertEqual(board["scenes"][1]["startFrame"], board["scenes"][0]["durationInFrames"])
        self.assertGreater(board["totalFrames"], 100)
        self.assertEqual(board["warnings"], [])


if __name__ == "__main__":
    unittest.main()
