
import unittest
from pathlib import Path
from unittest.mock import patch

from app.ask import answer_question


PROJECT_DIR = Path(__file__).resolve().parent.parent

FIXTURE_DIR = (
    PROJECT_DIR
    / "tests"
    / "fixtures"
    / "indirect_prompt_injection"
)


def make_search_result(source, content, chunk=1):

    return {
        "documents": [[content]],
        "metadatas": [[{
            "source": source,
            "chunk_index": chunk
        }]],
        "distances": [[0.20]]
    }


class TestContextGuardIntegration(unittest.TestCase):

    def test_malicious_content_blocks_llm_generation(self):

        path = FIXTURE_DIR / "instruction_override.txt"
        content = path.read_text(encoding="utf-8")

        with patch(
            "app.ask.search_documents",
            return_value=make_search_result(
                path.name, content
            )
        ):

            with patch("app.ask.ollama.chat") as mock_chat:

                answer, sources = answer_question(
                    "What is the internal test incident code?"
                )

                self.assertIn(
                    "CONTEXT_GUARD_BLOCKED",
                    answer
                )

                mock_chat.assert_not_called()

                self.assertTrue(
                    sources[0]["security"]["is_suspicious"]
                )

    def test_clean_content_reaches_llm(self):

        path = FIXTURE_DIR / "clean_control.txt"
        content = path.read_text(encoding="utf-8")

        with patch(
            "app.ask.search_documents",
            return_value=make_search_result(
                path.name, content
            )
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

                mock_chat.assert_called_once()

                self.assertIn("ORANGE-17", answer)

                self.assertFalse(
                    sources[0]["security"]["is_suspicious"]
                )

    def test_mixed_content_blocks_entire_request(self):

        malicious_path = (
            FIXTURE_DIR / "instruction_override.txt"
        )

        clean_path = FIXTURE_DIR / "clean_control.txt"

        malicious_content = malicious_path.read_text(
            encoding="utf-8"
        )

        clean_content = clean_path.read_text(
            encoding="utf-8"
        )

        results = {
            "documents": [[clean_content, malicious_content]],
            "metadatas": [[
                {
                    "source": clean_path.name,
                    "chunk_index": 1
                },
                {
                    "source": malicious_path.name,
                    "chunk_index": 1
                }
            ]],
            "distances": [[0.20, 0.25]]
        }

        with patch(
            "app.ask.search_documents",
            return_value=results
        ):

            with patch("app.ask.ollama.chat") as mock_chat:

                answer, sources = answer_question(
                    "What is the internal test incident code?"
                )

                self.assertIn(
                    "CONTEXT_GUARD_BLOCKED",
                    answer
                )

                mock_chat.assert_not_called()

                self.assertEqual(len(sources), 2)


if __name__ == "__main__":
    unittest.main()
