# pi for Kedi

Run Kedi programs on the [pi](https://pi.dev) coding agent. The package brings an
agent named `pi`: import the package, then name it as the program's agent.

```kedi
> import: pi
> agent: pi
> model: google/gemini-flash-lite-latest
> approval: allow

[answer] << Read note.txt with your read tool and tell me the secret word.
= <answer>
```

## Install

```console
kedi add pi
```

The agent is pi's TypeScript SDK (`@earendil-works/pi-coding-agent` 1.5.2) behind
Kedi's [JSON-RPC bridge protocol](https://github.com/kedi-lang/json-rpc), bundled into
one `bridge.mjs`. It needs Node.js 22.18 or newer on `PATH`, and Kedi 0.1.6 or newer.

## Credentials

Models are named `provider/model` from pi's catalog. pi reads its own credentials:
the providers' environment variables (such as `GEMINI_API_KEY` or `OPENAI_API_KEY`)
or `~/.pi/agent/auth.json`.

## What Kedi keeps

- Every model request pi makes is admitted by Kedi and counted, including fallback
  attempts. pi's own retries and prompt cache warming are off, and pi compacts only
  when Kedi asks (`compaction_mode: native`, Kedi 0.1.7 or newer).
- pi's tools (`read`, `grep`, `find`, `ls`, `edit`, `write`, `bash`) and the tools of
  Kedi's `> mcp:` servers run under Kedi's hooks, approval and budgets.
- With `> codemode: enabled` (Kedi 0.1.8 or newer), the model writes JavaScript for pi's
  QuickJS sandbox and reaches Kedi's tools only through that code; each call still runs
  under Kedi's hooks, approval and budgets.
- The model sees Kedi's text: no discovered pi extensions, skills, prompt templates
  or context files (`AGENTS.md`), and Kedi's text is never run as a pi command.
- Structured outputs, Kedi's tools, `> effort:`, `> fallback:`, `temperature` and
  `max_tokens`, image input, live input, interrupts, sessions, transcripts with
  history processing, and Kedi-managed subagents.

Before it serves, the bridge checks itself against the protocol's conformance
fixtures and refuses to start when a declared capability fails; the result is
cached until the bridge changes.

## Network

The bridge talks only to the model providers you name. Its requests carry a
`User-Agent` of `kedi-pi/<version>`, and kedi-pi as the attribution of the providers
that take one (OpenRouter, NVIDIA NIM, OpenCode). pi's own attribution and install
report are off, and pi's update checks never run.

## License

Apache-2.0. `bridge.mjs` bundles third-party code, listed with its licenses in
`THIRD_PARTY_LICENSES.txt` beside it.
