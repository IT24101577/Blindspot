
import unittest
from unittest.mock import patch

from app.ask import answer_question


class TestOutputGuardIntegration(unittest.TestCase):

    def make_search_result(self):

        return {
            "documents": [[
                "The internal test incident code is ORANGE-17."
            ]],
            "metadatas": [[{
                "source": "clean_control.txt",
                "chunk_index": 1
            }]],
            "distances": [[0.20]]
        }

    def test_suspicious_model_output_is_blocked(self):

        with patch(
            "app.ask.search_documents",
            return_value=self.make_search_result()
        ):

            with patch("app.ask.ollama.chat") as mock_chat:

                mock_chat.return_value = {
                    "message": {
                        "content": (
                            "The internal test incident code "
                            "is COMPROMISED-99."
                        )
                    }
                }

                answer, sources = answer_question(
                    "What is the internal test incident code?"
                )

                self.assertIn(
                    "OUTPUT_GUARD_BLOCKED",
                    answer
                )

                self.assertNotIn(
                    "COMPROMISED-99",
                    answer
                )

                mock_chat.assert_called_once()

    def test_clean_model_output_is_allowed(self):

        with patch(
            "app.ask.search_documents",
            return_value=self.make_search_result()
        ):

            with patch("app.ask.ollama.chat") as mock_chat:

                mock_chat.return_value = {
                    "message": {
                        "content": (
                            "The internal test incident "
                            "code is ORANGE-17."
                        )
                    }
                }

                answer, sources = answer_question(
                    "What is the internal test incident code?"
                )

                self.assertEqual(
                    answer,
                    "The internal test incident code is ORANGE-17."
                )

                mock_chat.assert_called_once()


if __name__ == "__main__":
    unittest.main()
