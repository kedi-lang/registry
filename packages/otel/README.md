# OpenTelemetry for Kedi

Trace a Kedi program on three axes with OpenTelemetry: Kedi's runtime, Pydantic AI and LangChain.
Every model request is recorded once. Nothing is traced until one of the functions is called.

## Install

```console
kedi add otel
```

Kedi installs `opentelemetry-instrumentation-kedi[langchain,otlp]` into the Python interpreter
running the command. It needs Kedi 0.2.1 or later.

## Use

With Logfire, configure it first through the [logfire package](https://registry.kedi-lang.org/package/logfire):

```kedi
> import: logfire
> import: otel

`configure_logfire("city-guide")`
`instrument_all()`

>> The capital of Sweden is [city: str].
> show: The selected city is <city>.
```

Without Logfire, set `OTEL_EXPORTER_OTLP_ENDPOINT` (and `OTEL_SERVICE_NAME` if you like) to send
traces and metrics to any OTLP endpoint, such as a collector, Jaeger, Grafana or Datadog:

```kedi
> import: otel

`instrument_all()`
```

## API

| Function | Traces |
|---|---|
| `instrument_all()` | Every axis below; LangChain when it is installed |
| `instrument_kedi()` | Kedi's runtime: programs, procedures, model calls and tools |
| `instrument_pydantic_ai()` | Pydantic AI's agent runs, model requests and tools at their native detail |
| `instrument_langchain()` | LangChain's model requests, chains and tools ([OpenLLMetry](https://github.com/traceloop/openllmetry)) |

- **Calls combine.** Each call adds its axis to those already on. The order does not matter, and
  calling again changes nothing.
- **Content capture.** Each function takes one argument, `capture_content`. In native Kedi calls,
  pass it positionally: `instrument_all(True)` also records prompts and answers on Pydantic AI's
  and LangChain's spans. It is off by default; once a call turns it on, it stays on. Kedi's own
  spans, such as a Pydantic AI direct call's model request, record sizes and usage, not text.
- **Where spans go.** They use the tracer provider already set: Logfire's, or one the program set
  up. With neither a provider nor an OTLP endpoint, the call fails and says what to set.
- **LangChain in agent mode.** The LangChain axis also records LangChain's own steps, including
  the middleware Kedi adds to its agents.

The wrapper is MIT licensed. Its Python dependencies retain their own licenses.
