# fast-agent for Kedi

Run Kedi programs on [fast-agent](https://fast-agent.ai). The package brings an agent named
`fast_agent`: import the package, then name it as the program's agent.

```kedi
> import: fast_agent
> agent: fast_agent
> model: google/gemini-3.1-flash-lite-preview
[answer] << Reply with exactly one word: ready
= <answer>
```

## Install

```console
kedi python install uv
kedi add fast_agent
```

It needs Kedi 0.1.7 or newer and uv. Code mode (`> codemode: enabled`) needs Kedi 0.1.8.

fast-agent pins its dependencies exactly, so it runs in a Python environment of the package's
own. `kedi add fast_agent` installs fast-agent 0.10.69 there from the package's lock, with a
Python uv manages. Nothing is installed into the Python running Kedi.

- **Cost.** The first install takes a few minutes and about 0.3 GB of disk.
- **Removal.** `kedi remove fast_agent` takes all of it with the package.

## Credentials

`> model:` names a fast-agent provider and model as `provider/model`, such as
`google/gemini-3.1-flash-lite-preview` or `anthropic/claude-haiku-4-5`. fast-agent reads the
provider's credentials from its environment variables, such as `GOOGLE_API_KEY` or
`OPENAI_API_KEY`. `GENERIC_BASE_URL` points the `generic` provider at any OpenAI-compatible
endpoint.

## What Kedi keeps

- **Model requests.** Every model request fast-agent makes is admitted by Kedi before it leaves
  the process. fast-agent's own retries are off, and a request it would send again behind
  Kedi's back is refused at the wire.
- **Tools.** Kedi's tools, its `> mcp:` servers' tools and fast-agent's own file tools and
  shell run under Kedi's hooks, approval and budgets. Reading a file is `read_only`, writing or
  editing one `mutating`, a shell command `sensitive`. fast-agent's tools work in the current
  directory. Any other tool fast-agent would add on its own is refused.
- **Code mode.** `> codemode: enabled` runs fast-agent's own code mode: the model writes Python
  for fast-agent's sandbox, whose functions are the same tools, and each call from code goes
  through Kedi as a direct call does. Code reaches files and the shell only through those
  functions.
- **Run features.** Structured outputs, sessions, transcripts, compaction, live input,
  interrupts, model fallback, effort, images and Kedi-managed subagents work.
- **Home.** fast-agent's home is a directory of the package's own, not `~/.fast-agent`.

Before it serves, the bridge checks itself against the protocol's conformance fixtures and
refuses to start when a declared capability fails.

## License

Apache-2.0 for the bridge. fast-agent is Apache-2.0, and is installed from PyPI.
