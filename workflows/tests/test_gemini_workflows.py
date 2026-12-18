"""Unit tests for the standalone gemini_workflows folder (mocked Gemini API)."""

from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

import gemini_client
import orchestrator_workers
import prompt_chaining
import routing


class TestGeminiWorkflows(unittest.TestCase):
    def test_local_file_tool_stays_inside_folder(self) -> None:
        self.assertIn("not allowed", gemini_client.read_local_file("../secret.txt"))
        self.assertIn("Augmented LLM", gemini_client.read_local_file("knowledge.json"))

    def test_call_with_fallback_switches_on_429(self) -> None:
        from google.genai import errors as genai_errors

        called: list[str] = []

        def fake_fn(model: str) -> str:
            called.append(model)
            if model == "gemini-3-flash-preview":
                raise genai_errors.ClientError(429, {"error": {"message": "Quota exceeded"}}, None)
            return "ok"

        res = gemini_client._call_with_fallback("gemini-3-flash-preview", fake_fn)
        self.assertEqual(res, "ok")
        self.assertEqual(called, ["gemini-3-flash-preview", "gemini-3.5-flash-lite"])

    def test_prompt_chaining_passes_gates(self) -> None:
        draft = " ".join(["hydration"] * 45)
        with patch(
            "prompt_chaining.generate_text",
            side_effect=[
                "- Glow reminder\n- Tracks daily water\n- Long battery life",
                draft,
            ],
        ):
            with patch(
                "prompt_chaining.stream_text",
                return_value="Botella inteligente que te recuerda hidratarte.",
            ):
                res = prompt_chaining.run_chain(
                    "Smart water bottle",
                    prompt_chaining.build_simple_chain("Translate into Spanish"),
                )

        self.assertTrue(res.passed)
        self.assertEqual(len(res.steps), 3)
        self.assertIn("Botella", res.final_output)

    def test_routing_dispatches_and_streams(self) -> None:
        with patch(
            "routing.chat_json",
            return_value={"route": "general_fast_stream", "confidence": 0.9, "reason": "Quick conceptual Q"},
        ):
            with patch(
                "routing.stream_text",
                return_value="Routing classifies requests; Prompt Chaining sequences steps.",
            ):
                res = routing.route_and_handle("Explain routing vs chaining", verbose=False)

        self.assertEqual(res["route"], "general_fast_stream")
        self.assertIn("Prompt Chaining", res["response"])

    def test_orchestrator_runs_workers_and_synthesizes(self) -> None:
        plan = {
            "analysis": "Split into local file check and cost math.",
            "subtasks": [
                {"id": "w1", "title": "Project Check", "instructions": "Inspect files", "use_tools": True},
                {"id": "w2", "title": "Cost", "instructions": "Compute cost", "use_tools": False},
            ],
        }
        with patch("orchestrator_workers.chat_json", return_value=plan):
            with patch("orchestrator_workers.run_tool_loop", return_value="Found 7 tools."):
                with patch("orchestrator_workers.generate_text", return_value="$8.80/month."):
                    with patch(
                        "orchestrator_workers.stream_text",
                        return_value="Brief: 7 tools active, estimated $8.80/month.",
                    ):
                        res = orchestrator_workers.run_orchestrator(
                            "Audit and cost", stream=True, verbose=False
                        )

        self.assertEqual(len(res["worker_outputs"]), 2)
        self.assertIn("$8.80/month", res["final_answer"])


if __name__ == "__main__":
    unittest.main()
