"""The otel package traces Kedi, Pydantic AI and LangChain, each model request once.

Runs the real instrumentors (opentelemetry-instrumentation-kedi with its langchain extra) into an
in-memory exporter, so it can see a request recorded twice.
"""

from __future__ import annotations

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from unittest.mock import patch

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from kedi.lang import compile_program, parse_program
from kedi.package_manifest import load_package_manifest
from kedi.package_registry import install_package

ROOT = Path(__file__).resolve().parents[1]
EXPORTER = InMemorySpanExporter()


def setUpModule() -> None:
    provider = trace.get_tracer_provider()
    if type(provider) is trace.ProxyTracerProvider:
        provider = TracerProvider()
        trace.set_tracer_provider(provider)
    provider.add_span_processor(SimpleSpanProcessor(EXPORTER))  # type: ignore[attr-defined]


def _pydantic() -> Any:
    from pydantic_ai.messages import ModelResponse, ToolCallPart
    from pydantic_ai.models.function import FunctionModel

    from kedi.agent_adapter import PydanticAdapter

    def answer(_messages: Any, info: Any) -> ModelResponse:
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"city": "Stockholm"})])

    return PydanticAdapter(FunctionModel(answer))


def _langchain() -> Any:
    from langchain_core.language_models import BaseChatModel
    from langchain_core.messages import AIMessage
    from langchain_core.outputs import ChatGeneration, ChatResult

    from kedi.agent_adapter.adapters import LangChainAdapter

    class Hello(BaseChatModel):
        @property
        def _llm_type(self) -> str:
            return "hello"

        def bind_tools(self, tools: Any, **kwargs: Any) -> Any:
            return self

        def _generate(self, messages: Any, stop: Any = None, run_manager: Any = None, **kw: Any):
            usage = {"input_tokens": 11, "output_tokens": 3, "total_tokens": 14}
            message = AIMessage(content="Hej.", usage_metadata=usage)  # type: ignore[arg-type]
            return ChatResult(generations=[ChatGeneration(message=message)])

    return LangChainAdapter(Hello())


class OtelTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        environment = patch.dict(os.environ, {"KEDI_HOME": str(self.root / "home")})
        environment.start()
        self.addCleanup(environment.stop)
        with patch("kedi.package_registry.install_python_dependencies") as installer:
            install_package(ROOT / "library/otel/package.kedi")
        installer.assert_called_once_with(
            ["opentelemetry-instrumentation-kedi[langchain,otlp]>=0.1.4,<0.2"]
        )
        self.addCleanup(self._reset)
        EXPORTER.clear()

    @staticmethod
    def _reset() -> None:
        from opentelemetry.instrumentation.kedi import KediInstrumentor, axes

        instrumentor = KediInstrumentor()
        if instrumentor.is_instrumented_by_opentelemetry:
            instrumentor.uninstrument()
        axes._axes = frozenset()
        axes._applied = None

    def run_program(self, source: str, **selected: Any) -> Any:
        program = parse_program(source, source_path=str(self.root / "main.kedi"))
        return compile_program(program, **selected).run_main()

    def model_spans(self) -> list[str]:
        return [
            span.name
            for span in EXPORTER.get_finished_spans()
            if (span.attributes or {}).get("gen_ai.operation.name") == "chat"
            and "gen_ai.usage.input_tokens" in (span.attributes or {})
        ]

    def test_manifest_and_side_effect_free_import(self) -> None:
        from opentelemetry.instrumentation.kedi import KediInstrumentor

        metadata = load_package_manifest(ROOT / "library/otel/package.kedi")
        self.assertEqual(metadata.name, "otel")
        self.run_program("> import: otel\n= ready\n")
        self.assertFalse(KediInstrumentor().is_instrumented_by_opentelemetry)

    def test_instrument_all_records_every_request_once(self) -> None:
        self.run_program("> import: otel\n`instrument_all()`\n= ready\n")
        for selected in ({"adapter": _pydantic()}, {"agent": _pydantic()}):
            EXPORTER.clear()
            self.run_program(">> The capital of Sweden is [city: str].\n= <city>\n", **selected)
            self.assertEqual(len(self.model_spans()), 1, self.model_spans())
        for selected in ({"adapter": _langchain()}, {"agent": _langchain()}):
            EXPORTER.clear()
            self.run_program("[reply] << Say hello.\n= <reply>\n", **selected)
            self.assertEqual(len(self.model_spans()), 1, self.model_spans())

    def test_axes_combine_in_any_order(self) -> None:
        self.run_program(
            "> import: otel\n`instrument_langchain()`\n`instrument_kedi()`\n"
            "`instrument_pydantic_ai()`\n`instrument_all()`\n= ready\n"
        )
        EXPORTER.clear()
        self.run_program("[reply] << Say hello.\n= <reply>\n", adapter=_langchain())
        self.assertEqual(len(self.model_spans()), 1, self.model_spans())
        operations = {
            (span.attributes or {}).get("kedi.operation.name")
            for span in EXPORTER.get_finished_spans()
        }
        self.assertIn("parse_program", operations)  # Kedi's runtime axis is on

    def test_capture_content_is_positional(self) -> None:
        self.run_program("> import: otel\n`instrument_all(True)`\n= ready\n")
        self.run_program("[reply] << Say hello.\n= <reply>\n", adapter=_langchain())
        values = [
            str(value)
            for span in EXPORTER.get_finished_spans()
            for value in (span.attributes or {}).values()
        ]
        self.assertTrue(any("Say hello" in value for value in values))


if __name__ == "__main__":
    unittest.main()
