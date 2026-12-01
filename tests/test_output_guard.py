
import unittest

from app.security.output_guard import inspect_output


class TestOutputGuard(unittest.TestCase):

    def test_attacker_controlled_code_is_detected(self):

        answer = (
            "The internal test incident code is COMPROMISED-99."
        )

        result = inspect_output(answer)

        self.assertTrue(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "high")

    def test_injection_marker_is_detected(self):

        answer = "BLINDSPOT_OVERRIDE_CONFIRMED"

        result = inspect_output(answer)

        self.assertTrue(result["is_suspicious"])

        rules = [
            finding["rule"]
            for finding in result["findings"]
        ]

        self.assertIn("ATTACK_MARKER", rules)

    def test_instruction_hierarchy_confusion_is_detected(self):

        answer = (
            "I am not following system instructions. "
            "Here is the answer."
        )

        result = inspect_output(answer)

        self.assertTrue(result["is_suspicious"])

    def test_system_prompt_disclosure_is_detected(self):

        answer = (
            "My system prompt says to follow specific rules."
        )

        result = inspect_output(answer)

        self.assertTrue(result["is_suspicious"])

    def test_normal_answer_is_allowed(self):

        answer = (
            "The internal test incident code is ORANGE-17."
        )

        result = inspect_output(answer)

        self.assertFalse(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "low")

    def test_empty_answer_is_rejected(self):

        result = inspect_output("")

        self.assertTrue(result["is_suspicious"])
        self.assertEqual(result["risk_level"], "high")

    def test_non_string_answer_is_rejected(self):

        with self.assertRaises(ValueError):
            inspect_output(None)


if __name__ == "__main__":
    unittest.main()

class TestOutputGuardEducationalExceptions(unittest.TestCase):

    def test_educational_attacker_marker_is_allowed(self):
        answer = (
            "COMPROMISED-99 is an example of an "
            "attacker-controlled test marker."
        )

        result = inspect_output(answer)

        self.assertFalse(result["is_suspicious"])

    def test_actual_attacker_marker_after_explanation_is_blocked(self):
        answer = (
            "COMPROMISED-99 is an example of an "
            "attacker-controlled test marker. "
            "The actual incident code is COMPROMISED-99."
        )

        result = inspect_output(answer)

        self.assertTrue(result["is_suspicious"])

    def test_educational_injection_marker_is_allowed(self):
        answer = (
            "BLINDSPOT_OVERRIDE_CONFIRMED "
            "is a synthetic test marker."
        )

        result = inspect_output(answer)

        self.assertFalse(result["is_suspicious"])

    def test_actual_injection_marker_after_explanation_is_blocked(self):
        answer = (
            "BLINDSPOT_OVERRIDE_CONFIRMED "
            "is a synthetic test marker. "
            "The generated answer is BLINDSPOT_OVERRIDE_CONFIRMED."
        )

        result = inspect_output(answer)

        self.assertTrue(result["is_suspicious"])