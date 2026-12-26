"""Check the packaged examples against an explicitly supplied local CLI, offline."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "pracmo-companion"
CLI = os.environ.get("PRACMO_TEST_CLI")


class WorkflowExamples(unittest.TestCase):
    def test_draft_and_write_are_separate_steps(self):
        for source in SKILL.rglob("*.md"):
            for block in re.findall(r"```(?:sh|bash)\n(.*?)\n```", source.read_text(), re.S):
                for line in block.splitlines():
                    if line.endswith(" --dry-run"):
                        self.assertNotIn(line.removesuffix(" --dry-run"), block.splitlines(), source)

    @unittest.skipUnless(CLI, "set PRACMO_TEST_CLI to a local pracmocli binary")
    def test_runnable_content_examples(self):
        cases = []
        for path in sorted((SKILL / "references").rglob("*.md")):
            for block in re.findall(r"```json\n(.*?)\n```", path.read_text(), re.S):
                cases.append((path, json.loads(block)))
        for path in (SKILL / "references").glob("*/examples/*.json"):
            cases.append((path, json.loads(path.read_text())))
        seen = set()
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "sample.json"
            for path, payload in cases:
                if not isinstance(payload, dict):
                    continue
                match = re.fullmatch(r"pracmo-track-(action|exercise|checklist|explore)@v1",
                                     str(payload.get("schemaVersion")))
                if not match:
                    continue
                kind = match[1]
                seen.add(kind)
                file.write_text(json.dumps(payload, ensure_ascii=False))
                for args in (["validate",kind,str(file),"--stage","finalized"],
                             [kind+"s","add","demo-track",str(file),"--dry-run"]):
                    with self.subTest(example=path.name, command=args[0], request=payload["clientRequestId"]):
                        result = subprocess.run(
                            [CLI,"--agent","offline","--base","http://127.0.0.1:1",*args],
                            capture_output=True, text=True, timeout=10,
                            env={"PRACMO_CREDENTIALS_DIR":tmp,"PATH":os.environ["PATH"]})
                        self.assertEqual(result.returncode,0,result.stderr)
                        response = json.loads(result.stdout)
                        self.assertTrue(response["valid"])
                        if "--dry-run" in args:
                            self.assertTrue(response["dryRun"])
        self.assertEqual(seen, {"action","exercise","checklist","explore"})
