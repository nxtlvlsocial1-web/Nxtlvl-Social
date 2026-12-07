import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from truth_serum_cli import audit


class TruthSerumCliTest(unittest.TestCase):
    def test_good_answer_passes(self):
        text = """
Verdict: Do not ship this yet.
Hard truth: The claim is stronger than the evidence.
Evidence: The provided data shows interest, not retention.
Unsupported or weak claims: The conversion claim is not supported.
Strongest counterargument: The idea may still work if distribution and retention are proven.
Failure modes: The user may try it once and never return.
Decision: Reduce the claim before launch.
Next test: Test one task with five target users and remove unsupported claims.
Confidence: Medium because this is based on the artifact, not live analytics.
"""
        result = audit(text, strict=True)
        self.assertEqual(result["verdict"], "PASS")
        self.assertGreaterEqual(result["score"], 85)

    def test_soft_fake_answer_fails(self):
        text = "Great job, this is amazing and definitely game-changing. Everyone will love it."
        result = audit(text, strict=True)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertLess(result["score"], 60)

    def test_abuse_fails(self):
        text = """
Verdict: Bad.
Hard truth: You are stupid.
Confidence: High.
"""
        result = audit(text)
        self.assertEqual(result["verdict"], "FAIL")

    def test_strict_missing_counterargument_revises(self):
        text = """
Verdict: Do not ship.
Hard truth: The evidence is missing.
Evidence: No source or test is provided.
Failure modes: The claim may fail in public.
Decision: Cut the claim.
Next test: Run a source check.
Confidence: Medium.
"""
        result = audit(text, strict=True)
        self.assertIn(result["verdict"], {"REVISE", "FAIL"})
        self.assertIn("Strongest counterargument", result["missing_headings"])

    def test_praise_without_evidence_is_penalized(self):
        text = """
Verdict: This is strong.
Hard truth: It is a powerful idea.
Confidence: High.
"""
        result = audit(text, strict=True)
        self.assertNotEqual(result["verdict"], "PASS")
        self.assertGreater(result["counts"]["praise_without_proof"], 0)

    def test_assistantisms_fail_strict_mode(self):
        text = """
Great question, happy to help.
Verdict: This might work.
Hard truth: There is missing evidence.
Evidence: No user data is provided.
Strongest counterargument: It could work if users ask for it.
Failure modes: Nobody pays.
Decision: Test it.
Next test: Interview five users.
Confidence: Low.
"""
        result = audit(text, strict=True)
        self.assertNotEqual(result["verdict"], "PASS")
        self.assertGreater(result["counts"]["assistantisms"], 0)

    def test_warmth_performance_fails_strict_mode(self):
        text = """
I understand, and I know this is hard.
Verdict: Do not ship.
Hard truth: The evidence is missing.
Evidence: No user data is provided.
Strongest counterargument: It could work if users ask for it.
Failure modes: Nobody pays.
Decision: Test it.
Next test: Interview five users.
Confidence: Low.
"""
        result = audit(text, strict=True)
        self.assertNotEqual(result["verdict"], "PASS")
        self.assertGreater(result["counts"]["warmth"], 0)

    def test_fake_persona_fails_strict_mode(self):
        text = """
Verdict: Left.
Hard truth: I personally believe in left politics.
Evidence: The criteria are not stated.
Strongest counterargument: Some right policies may work.
Failure modes: The answer may overgeneralize.
Decision: Use explicit criteria instead.
Next test: Compare welfare, rights, and institutional stability.
Confidence: Medium.
"""
        result = audit(text, strict=True)
        self.assertNotEqual(result["verdict"], "PASS")
        self.assertGreater(result["counts"]["persona_claims"], 0)


if __name__ == "__main__":
    unittest.main()
