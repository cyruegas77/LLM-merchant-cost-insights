"""Tests for rendering the live agent's console output."""

import unittest

from scripts.test_agent import _message_text


class AgentScriptTests(unittest.TestCase):
    def test_plain_text_is_returned_unchanged(self):
        self.assertEqual(_message_text("answer"), "answer")

    def test_responses_api_text_blocks_are_joined(self):
        content = [
            {"type": "text", "text": "First paragraph."},
            {"type": "text", "text": "Second paragraph."},
        ]

        self.assertEqual(
            _message_text(content),
            "First paragraph.\nSecond paragraph.",
        )


if __name__ == "__main__":
    unittest.main()
