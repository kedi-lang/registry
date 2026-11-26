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
one `bridge.mjs`. It needs Node.js 22.18 or newer on `PATH`, and a Kedi version with
package adapters: Kedi's `stable` branch until its next release.

## Credentials

Models are named `provider/model` from pi's catalog. pi reads its own credentials:
the providers' environment variables (such as `GEMINI_API_KEY` or `OPENAI_API_KEY`)
or `~/.pi/agent/auth.json`.

## What Kedi keeps

- Every model request pi makes is admitted by Kedi and counted, including fallback
  attempts. pi's own retries, automatic compaction and prompt cache warming are off.
- pi's tools (`read`, `grep`, `find`, `ls`, `edit`, `write`, `bash`) and the tools of
  Kedi's `> mcp:` servers run under Kedi's hooks, approval and budgets.
- The model sees Kedi's text: no discovered pi extensions, skills, prompt templates
  or context files (`AGENTS.md`), and Kedi's text is never run as a pi command.
- Structured outputs, Kedi's tools, `> effort:`, `> fallback:`, `temperature` and
  `max_tokens`, image input, live input, interrupts, sessions, transcripts with
  history processing, and Kedi-managed subagents.

Before it serves, the bridge checks itself against the protocol's conformance
fixtures and refuses to start when a declared capability fails; the result is
cached until the bridge changes.

## Network

The bridge talks only to the model providers you name. pi identifies itself with a
`User-Agent` of `pi/<version>`, and adds pi's attribution headers for OpenRouter,
NVIDIA NIM and OpenCode only. The bridge never runs pi's interactive mode, so pi's
install report and update checks are never sent.

## License

Apache-2.0. `bridge.mjs` bundles third-party code, listed with its licenses in
`THIRD_PARTY_LICENSES.txt` beside it.
