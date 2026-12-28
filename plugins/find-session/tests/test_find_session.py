"""Run with python3 -I plugins/find-session/tests/test_find_session.py."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import UUID

SCRIPT = Path(__file__).resolve().parents[1] / "skills/find-session/scripts/find_session.py"
A = "00000000-0000-4000-8000-000000000001"
B = "00000000-0000-4000-8000-000000000002"
C = "00000000-0000-4000-8000-000000000003"
D = "00000000-0000-4000-8000-000000000004"


class FindSessionTests(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name).resolve()

    def claude(self, sid):
        slug = str(self.home).replace("/", "-").replace(".", "-")
        path = self.home / ".claude/projects" / slug / f"{sid}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"message": {"role": "user", "content": "nebula"}}) + "\n")
        return path

    def codex(self, sid, *, parent=None, metadata=True, thread_source="subagent", text="nebula"):
        path = self.home / ".codex/sessions/2026/01/01" / f"rollout-2026-01-01T00-00-00-{sid}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        meta = {"id": sid, "session_id": parent or sid, "cwd": str(self.home)}
        if parent:
            meta.update(thread_source=thread_source, parent_thread_id=parent)
        message = {"type": "message", "role": "user",
                   "content": [{"type": "input_text", "text": text}]}
        rows = [{"type": "session_meta", "payload": meta}] if metadata else []
        rows.append({"type": "response_item", "payload": message})
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))

    def search(self, *args, **ids):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *args], cwd=self.home,
            env={"HOME": str(self.home), "PATH": os.environ["PATH"], **ids},
            capture_output=True, text=True, check=True,
        )

    def check_results(self, expected, *args, **ids):
        data = json.loads(self.search("--json", *args, **ids).stdout)
        self.assertCountEqual([(s["source"], s["session_id"]) for s in data["sessions"]], expected)
        self.assertEqual(data["total"], len(expected))
        self.assertEqual(data["shown"], len(expected))
        self.assertEqual(data["untitled_count"], len(expected))

    def test_claude_skips_only_its_own_id(self):
        self.claude(A)
        self.claude(B)
        self.codex(A)
        self.check_results([("claude", B), ("codex", A)], "nebula", CLAUDE_CODE_SESSION_ID=A)

    def test_codex_skips_only_its_own_id(self):
        self.codex(A)
        self.codex(B)
        self.claude(A)
        for key in ("CODEX_THREAD_ID", "CODEX_SESSION_ID"):
            with self.subTest(key=key):
                self.check_results([("codex", B), ("claude", A)], "nebula", **{key: A})

    def test_nested_hosts(self):
        self.claude(A)
        self.claude(B)
        self.codex(A)
        self.codex(B)
        self.check_results([("claude", B), ("codex", A)], "--all",
                           CLAUDE_CODE_SESSION_ID=A, CODEX_THREAD_ID=B, CODEX_SESSION_ID=B)

    def test_calling_subagent_skips_its_thread_and_root_but_keeps_sibling(self):
        self.codex(A)
        self.codex(B, parent=A)
        self.codex(C, parent=A)
        self.codex(D)
        ids = {"CODEX_SESSION_ID": A, "CODEX_THREAD_ID": B}
        self.check_results([("codex", D)], "nebula", **ids)
        self.check_results([("codex", C), ("codex", D)], "--all", "--include-subagents", **ids)

    def test_guardian_reviews_require_include_subagents(self):
        self.codex(A)
        self.codex(B, parent=A, thread_source="guardian_review")
        self.check_results([("codex", A)], "--codex")
        self.check_results([("codex", A)], "--all", "nebula")
        self.check_results([("codex", A), ("codex", B)], "--include-subagents", "nebula")

    def test_guardian_in_user_text_is_searchable(self):
        self.codex(A, text="Explain guardian reviews and the guardian_review marker")
        self.check_results([("codex", A)], "guardian")

    def test_no_known_id_keeps_both_hosts(self):
        self.claude(A)
        self.codex(B)
        for ids in ({}, {"CLAUDE_CODE_SESSION_ID": "", "CODEX_THREAD_ID": ""},
                    {"CLAUDE_CODE_SESSION_ID": A[:-1], "CODEX_THREAD_ID": B[:-1]}):
            with self.subTest(ids=ids):
                self.check_results([("claude", A), ("codex", B)], "--all", **ids)

    def test_codex_filename_fallback(self):
        self.codex(A, metadata=False)
        self.codex(B, metadata=False)
        self.check_results([("codex", B)], "--all", "--codex", CODEX_THREAD_ID=A)

    def test_exclusion_precedes_result_limit(self):
        config = json.loads((SCRIPT.parents[1] / "config.json").read_text())
        others = [str(UUID(int=i + 1)) for i in range(config["max_results"])]
        for sid in others:
            os.utime(self.claude(sid), (1000, 1000))
        os.utime(self.claude(A), (2000, 2000))
        self.check_results([("claude", sid) for sid in others], "--claude", CLAUDE_CODE_SESSION_ID=A)

    def test_counts_and_empty_results(self):
        self.claude(A)
        self.codex(B)
        result = self.search("nebula", CODEX_THREAD_ID=B)
        self.assertIn('Found 1 matching "nebula"', result.stdout)
        self.assertIn("UNTITLED_COUNT=1 TOTAL_SHOWN=1", result.stderr)
        ids = {"CLAUDE_CODE_SESSION_ID": A, "CODEX_THREAD_ID": B}
        result = self.search("nebula", **ids)
        self.assertIn("No matching sessions found in current project.", result.stdout)
        self.assertEqual(result.stderr, "")
        self.check_results([], "nebula", **ids)


if __name__ == "__main__":
    unittest.main()
