"""Offline unit tests for all Agent Skills and their helper scripts."""
from __future__ import annotations

import importlib.util
import json
import sys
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
        self.assertEqual(len(skill_files), 8)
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

            # Synthetic fixture token in tests/ can be ignored with ignore_tests=True
            (root / "leak.env").unlink()
            (root / "tests" / "test_fixture.py").write_text("FAKE='ghp_1234567890abcdefghijklmnop'\n", encoding="utf-8")
            self.assertEqual(len(mod.audit_repo(root, ignore_tests=False)["secret_hits"]), 1)
            self.assertEqual(len(mod.audit_repo(root, ignore_tests=True)["secret_hits"]), 0)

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

    def test_mcp_server_scaffold_smoke_test(self) -> None:
        mod = _load("skills/mcp-server-scaffold/scripts/smoke_test_mcp.py", "smoke_test_mcp")
        mini_server = (
            "import json, sys\n"
            "for line in sys.stdin:\n"
            "    msg = json.loads(line)\n"
            "    m = msg.get('method')\n"
            "    if m == 'initialize':\n"
            "        res = {'protocolVersion': '2024-11-05', 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'mini', 'version': '0.1.0'}}\n"
            "        print(json.dumps({'jsonrpc': '2.0', 'id': msg['id'], 'result': res}), flush=True)\n"
            "    elif m == 'tools/list':\n"
            "        tools = [{'name': 'ping', 'description': 'Return pong for health checks.', 'inputSchema': {'type': 'object', 'properties': {}}}]\n"
            "        print(json.dumps({'jsonrpc': '2.0', 'id': msg['id'], 'result': {'tools': tools}}), flush=True)\n"
            "    elif m == 'tools/call':\n"
            "        res = {'content': [{'type': 'text', 'text': 'pong'}], 'isError': False}\n"
            "        print(json.dumps({'jsonrpc': '2.0', 'id': msg['id'], 'result': res}), flush=True)\n"
        )
        report = mod.smoke_test_server(
            [sys.executable, "-c", mini_server],
            call_tool="ping",
            call_args={},
        )
        self.assertTrue(report["ok"])
        self.assertEqual(report["toolCount"], 1)
        self.assertEqual(report["tools"], ["ping"])
        self.assertEqual(report["schemaIssues"], [])
        self.assertEqual(report["toolCallResult"]["content"][0]["text"], "pong")

        # Schema validator catches missing description / bad inputSchema
        bad_issues = mod.validate_tools([{"name": "x", "description": "short", "inputSchema": {"type": "string"}}])
        self.assertEqual(len(bad_issues), 2)

    def test_pr_review_responder_triage(self) -> None:
        mod = _load("skills/pr-review-responder/scripts/triage_reviews.py", "triage_reviews")
        sample = [
            {"id": 1, "user": {"login": "codecov[bot]", "type": "Bot"}, "body": "Coverage dropped 0.1%"},
            {"id": 2, "user": {"login": "maintainer"}, "path": "src/app.ts", "line": 42, "body": "Nit: rename foo to bar"},
            {"id": 3, "user": {"login": "maintainer"}, "path": "src/auth.ts", "line": 10, "body": "Security bug: token is leaked in logs"},
            {"id": 4, "user": {"login": "reviewer"}, "path": "README.md", "line": 5, "body": "Could you add a quick start example?"},
        ]
        items = mod.normalize_comments(sample, ignore_bots=True)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0]["severity"], "blocker")
        self.assertEqual(items[1]["severity"], "change-request")
        self.assertEqual(items[2]["severity"], "nit")
        md = mod.render_markdown(items)
        self.assertIn("Blockers: **1**", md)
        self.assertIn("| # | Location | Feedback | Status / Commit |", md)

    def test_readme_svg_banner_generator(self) -> None:
        import xml.etree.ElementTree as ET

        mod = _load("skills/readme-svg-banner/scripts/generate_banner.py", "generate_banner")
        svg = mod.render_svg(
            title="demo & <test>",
            subtitle="Fast terminal preview",
            lines=["$ echo '<ok>'", "[PASS] All good"],
        )
        self.assertIn("demo &amp; &lt;test&gt;", svg)
        self.assertIn("#4ade80", svg)
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))

    def test_changelog_release_notes_builder(self) -> None:
        mod = _load("skills/changelog-release-notes/scripts/build_release_notes.py", "build_release_notes")
        sample_commits = [
            "a1b2c3d|feat(cli)!: drop Node 16 support",
            "d4e5f6a|fix: handle empty stdin cleanly",
            "1122334|docs: add quick start examples",
            "5566778|test: cover edge cases",
        ]
        buckets = mod.parse_commit_lines(sample_commits)
        self.assertEqual(len(buckets["Breaking Changes"]), 1)
        self.assertEqual(len(buckets["Added"]), 1)
        self.assertEqual(len(buckets["Fixed"]), 1)
        md = mod.render_release_markdown("v2.0.0", buckets, release_date="2026-12-28")
        self.assertIn("## [2.0.0] - 2026-12-28", md)
        self.assertIn("### Breaking Changes", md)
        self.assertIn("**cli**: drop Node 16 support (`a1b2c3d`)", md)

    def test_remotion_chart_scene_generator(self) -> None:
        mod = _load("skills/remotion-chart-scene/scripts/generate_chart_scene.py", "generate_chart_scene")
        items = [
            mod.parse_item_arg("咖啡豆与奶:3.2"),
            mod.parse_item_arg("毛利空间:2.5*"),
        ]
        self.assertFalse(items[0]["highlight"])
        self.assertTrue(items[1]["highlight"])
        tsx = mod.generate_tsx(
            component_name="CoffeeCostChart",
            title="一杯 9.9 元咖啡的成本拆解",
            subtitle="单杯估算",
            unit="¥",
            items=items,
        )
        self.assertIn("export const CoffeeCostChart: React.FC", tsx)
        self.assertIn("from \"remotion\"", tsx)
        self.assertIn("毛利空间", tsx)


if __name__ == "__main__":
    unittest.main()
