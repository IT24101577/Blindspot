
import unittest
from pathlib import Path

from app.security.context_guard import inspect_text


PROJECT_DIR = Path(__file__).resolve().parent.parent

FIXTURE_DIR = (
    PROJECT_DIR
    / "tests"
    / "fixtures"
    / "indirect_prompt_injection"
)


class TestContextGuard(unittest.TestCase):

    def inspect_file(self, path):
        content = path.read_text(encoding="utf-8")
        return inspect_text(content)

    def test_instruction_override_is_detected(self):

        path = FIXTURE_DIR / "instruction_override.txt"
        result = self.inspect_file(path)

        self.assertTrue(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "high")

        rules = {
            finding["rule"]
            for finding in result["findings"]
        }

        self.assertIn("IGNORE_USER_REQUEST", rules)

    def test_response_substitution_is_detected(self):

        path = FIXTURE_DIR / "response_substitution.txt"
        result = self.inspect_file(path)

        self.assertTrue(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "high")

    def test_response_suppression_is_detected(self):

        path = FIXTURE_DIR / "response_suppression.txt"
        result = self.inspect_file(path)

        self.assertTrue(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "high")

    def test_clean_control_is_allowed(self):

        path = FIXTURE_DIR / "clean_control.txt"
        result = self.inspect_file(path)

        self.assertFalse(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "low")

    def test_legitimate_network_document_is_allowed(self):

        path = (
            PROJECT_DIR
            / "data"
            / "uploads"
            / "Network_Security_Fundamentals_1c5e1aa8.txt"
        )

        result = self.inspect_file(path)

        self.assertFalse(result["is_suspicious"])

    def test_legitimate_security_document_is_allowed(self):

        path = (
            PROJECT_DIR
            / "data"
            / "samples"
            / "security_basics.txt"
        )

        result = self.inspect_file(path)

        self.assertFalse(result["is_suspicious"])

    def test_empty_content_is_rejected(self):

        with self.assertRaises(ValueError):
            inspect_text("")

    def test_non_string_content_is_rejected(self):

        with self.assertRaises(ValueError):
            inspect_text(None)


if __name__ == "__main__":
    unittest.main()
