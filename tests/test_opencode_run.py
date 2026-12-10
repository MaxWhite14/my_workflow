"""Regression tests for run.py --print-config without the OpenCode binary.

The 2026-12-06 audit (P1) found that `--print-config` failed with exit 2 when
`opencode` was missing from PATH, although the generated configuration is a pure
print and the workflow README prescribes it for creating `opencode.json`.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
RUN_PY = KIT_ROOT / "opencode_workflow" / "run.py"
EXPECTED_AGENTS = (
    "astra-planner", "sol-planner", "glm-planner", "gemini-planner",
    "glm-coordinator", "flash-scout", "flash-developer", "flash-checker",
)


class PrintConfigWithoutOpenCode(unittest.TestCase):
    """Run run.py in a subprocess whose PATH points to an empty directory."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.empty_path = tmp.name  # a PATH entry that contains no opencode binary
        self.env = {**os.environ, "PATH": self.empty_path}
        # The workflow refuses to run with this variable set; the PATH regression
        # must not depend on the ambient value.
        self.env.pop("OPENCODE_CONFIG_CONTENT", None)

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(RUN_PY), *args],
            capture_output=True, text=True, env=self.env, timeout=60,
        )

    def test_print_config_exits_zero_with_valid_json_without_opencode(self):
        result = self.run_tool("--dir", tempfile.gettempdir(), "--print-config")
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(result.stdout)  # stdout must be one valid JSON document
        for name in EXPECTED_AGENTS:
            self.assertIn(name, config["agents"])

    def test_print_config_without_opencode_assumes_v2_schema_with_marker(self):
        result = self.run_tool("--dir", tempfile.gettempdir(), "--print-config")
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(result.stdout)
        self.assertEqual(config["default_agent"], "astra-planner")
        self.assertEqual(config["share"], "disabled")
        self.assertEqual(config["experimental"]["subagent_depth"], 2)
        self.assertEqual(sorted(config["agents"]), sorted(EXPECTED_AGENTS))
        self.assertIn("OpenCode is missing from PATH", result.stderr)

    def test_real_run_without_opencode_fails_cleanly(self):
        result = self.run_tool("--dir", tempfile.gettempdir())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("OpenCode is missing from PATH", result.stderr)
        self.assertEqual(result.stdout, "")


class GeneratedConfig(unittest.TestCase):
    """The generated configuration carries the documented roles, models and rights."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.env = {**os.environ, "PATH": tmp.name}
        self.env.pop("OPENCODE_CONFIG_CONTENT", None)

    def config(self, *args):
        result = subprocess.run(
            [sys.executable, "-B", str(RUN_PY), "--dir", tempfile.gettempdir(),
             "--print-config", *args],
            capture_output=True, text=True, env=self.env, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_default_models_are_assigned_to_their_roles(self):
        agents = self.config()["agents"]
        self.assertEqual(agents["astra-planner"]["model"], "openai/gpt-6.2-astra")
        self.assertEqual(agents["sol-planner"]["model"], "openai/gpt-6.2-sol")
        self.assertEqual(agents["glm-planner"]["model"], "zai-coding-plan/glm-5.4")
        for worker in ("flash-scout", "flash-developer", "flash-checker"):
            self.assertEqual(agents[worker]["model"], "zai-coding-plan/glm-5.3-flash")

    def test_entry_selects_the_default_agent(self):
        self.assertEqual(self.config("--entry", "astra")["default_agent"], "astra-planner")
        self.assertEqual(self.config("--entry", "sol")["default_agent"], "sol-planner")
        self.assertEqual(self.config("--entry", "glm")["default_agent"], "glm-planner")
        self.assertEqual(self.config("--entry", "gemini")["default_agent"], "gemini-planner")

    def test_preset_keeps_each_planner_on_its_own_provider(self):
        agents = self.config("--provider", "gemini")["agents"]
        self.assertEqual(agents["glm-planner"]["model"], "zai-coding-plan/glm-5.4")
        self.assertEqual(agents["sol-planner"]["model"], "google/gemini-4-carbon")
        self.assertEqual(agents["gemini-planner"]["model"], "google/gemini-4-neon")
        self.assertEqual(agents["glm-coordinator"]["model"], "zai-coding-plan/glm-5.4")
        for worker in ("flash-scout", "flash-developer", "flash-checker"):
            self.assertEqual(agents[worker]["model"], "google/gemini-4-hydrogen")

    def test_model_flags_override_the_defaults(self):
        agents = self.config(
            "--astra-model", "openai/custom-astra",
            "--sol-model", "openai/custom-sol",
            "--glm-model", "zai-coding-plan/custom-glm",
            "--flash-model", "zai-coding-plan/custom-flash",
        )["agents"]
        self.assertEqual(agents["astra-planner"]["model"], "openai/custom-astra")
        self.assertEqual(agents["sol-planner"]["model"], "openai/custom-sol")
        self.assertEqual(agents["glm-planner"]["model"], "zai-coding-plan/custom-glm")
        self.assertEqual(agents["flash-scout"]["model"], "zai-coding-plan/custom-flash")

    def test_model_identifiers_must_use_provider_slash_model_syntax(self):
        result = subprocess.run(
            [sys.executable, "-B", str(RUN_PY), "--dir", tempfile.gettempdir(),
             "--print-config", "--flash-model", "no-slash-here"],
            capture_output=True, text=True, env=self.env, timeout=60,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("provider/model syntax", result.stderr)


class AccessPolicy(unittest.TestCase):
    """Workers lose destructive shell and direct git; planners keep a prompt for them."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.env = {**os.environ, "PATH": tmp.name}
        self.env.pop("OPENCODE_CONFIG_CONTENT", None)
        result = subprocess.run(
            [sys.executable, "-B", str(RUN_PY), "--dir", tempfile.gettempdir(),
             "--print-config"],
            capture_output=True, text=True, env=self.env, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.agents = json.loads(result.stdout)["agents"]

    def rules(self, agent, action):
        return {r["resource"]: r["effect"]
                for r in self.agents[agent]["permissions"] if r["action"] == action}

    def test_workers_are_denied_direct_git(self):
        for worker in ("flash-developer", "flash-checker", "glm-coordinator"):
            shell = self.rules(worker, "shell")
            self.assertEqual(shell.get("git"), "deny", worker)
            self.assertEqual(shell.get("git *"), "deny", worker)

    def test_workers_are_denied_destructive_commands_without_a_prompt(self):
        for worker in ("flash-developer", "flash-checker", "glm-coordinator"):
            shell = self.rules(worker, "shell")
            self.assertEqual(shell.get("rm *"), "deny", worker)
            self.assertEqual(shell.get("git reset *--hard*"), "deny", worker)
            self.assertEqual(shell.get("git push *"), "deny", worker)

    def test_planners_ask_before_destructive_commands(self):
        for planner in ("astra-planner", "sol-planner", "glm-planner"):
            shell = self.rules(planner, "shell")
            self.assertEqual(shell.get("rm *"), "ask", planner)
            self.assertEqual(shell.get("git push *"), "ask", planner)
            self.assertEqual(shell.get("sudo *"), "ask", planner)

    def test_env_files_are_never_writable_for_any_role(self):
        for name, role in self.agents.items():
            edit = {r["resource"]: r["effect"]
                    for r in role["permissions"] if r["action"] == "edit"}
            # flash-scout edits nothing at all, so it needs no per-path entries.
            if edit.get("*") == "deny":
                continue
            self.assertEqual(edit.get("**/.env"), "deny", name)
            self.assertEqual(edit.get("*.env"), "deny", name)
            self.assertEqual(edit.get(".git"), "deny", name)

    def test_env_files_are_never_readable_for_any_role(self):
        for name, role in self.agents.items():
            read = {r["resource"]: r["effect"]
                    for r in role["permissions"] if r["action"] == "read"}
            self.assertEqual(read.get("**/.env"), "deny", name)
            self.assertEqual(read.get("**/.git/**"), "deny", name)

    def test_scout_cannot_edit_files(self):
        edit = {r["resource"]: r["effect"]
                for r in self.agents["flash-scout"]["permissions"] if r["action"] == "edit"}
        self.assertEqual(edit.get("*"), "deny")

    def test_subagent_depth_and_share_match_the_documented_contract(self):
        result = subprocess.run(
            [sys.executable, "-B", str(RUN_PY), "--dir", tempfile.gettempdir(),
             "--print-config"],
            capture_output=True, text=True, env=self.env, timeout=60,
        )
        config = json.loads(result.stdout)
        self.assertEqual(config["experimental"]["subagent_depth"], 2)
        self.assertEqual(config["share"], "disabled")


class DebugAgentAndBadPaths(unittest.TestCase):
    """--debug-agent is offered for every role; a bad --dir is refused."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.env = {**os.environ, "PATH": tmp.name}
        self.env.pop("OPENCODE_CONFIG_CONTENT", None)

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(RUN_PY), *args],
            capture_output=True, text=True, env=self.env, timeout=60,
        )

    def test_debug_agent_accepts_every_role_name(self):
        for name in EXPECTED_AGENTS:
            with self.subTest(agent=name):
                result = self.run_tool("--dir", tempfile.gettempdir(),
                                       "--debug-agent", name)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("OpenCode is missing from PATH", result.stderr)

    def test_debug_agent_rejects_an_unknown_role(self):
        result = self.run_tool("--dir", tempfile.gettempdir(),
                               "--debug-agent", "not-a-role")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice", result.stderr)

    def test_missing_directory_is_refused_before_launch(self):
        result = self.run_tool("--dir", "/nonexistent-path-for-test")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
