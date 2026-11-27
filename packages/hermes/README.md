# Hermes Agent for Kedi

Run Kedi programs on [Hermes Agent](https://github.com/NousResearch/hermes-agent) (Nous Research).
The package brings an agent named `hermes`: import the package, then name it as the program's
agent.

```kedi
> import: hermes
> agent: hermes
> model: gemini/gemini-3.5-flash-lite
[answer] << Reply with exactly one word: ready
= <answer>
```

## Install

```console
kedi python install uv
kedi add hermes
```

It needs Kedi 0.1.7 or newer, uv and git.

Hermes ships no wheel: it runs from a source checkout, installed from its own lock. So
`kedi add hermes`:
1. checks out Hermes v0.23.4 (one commit, without history) inside the installed package;
2. installs it there with `uv sync --frozen`, with a Python uv manages.

Nothing is installed into the Python running Kedi.

- **Cost.** The first install takes a few minutes and about 0.5 GB of disk.
- **Removal.** `kedi remove hermes` takes all of it with the package.

## Credentials

`> model:` names a Hermes provider and model as `provider/model`. Hermes reads the provider's
credentials from its environment variables, such as `GEMINI_API_KEY` or `OPENROUTER_API_KEY`.

For a local or private endpoint, point `KEDI_HERMES_PROVIDERS` at a YAML file with Hermes's
`providers:` mapping, and name the provider in `> model:`. The bridge does not read your
`~/.hermes/config.yaml`.

## What Kedi keeps

- **Model requests.** Every model request Hermes makes is admitted by Kedi before it leaves the
  process, including Hermes's own retries and its provider's native API. A request Kedi refuses
  never reaches the network.
- **Tools.** Kedi's tools run under Kedi's hooks, approval and budgets. Hermes's tool search is
  off, so the model sees the tools Kedi gives it.
- **Run features.** Structured outputs, live input, interrupts, sessions and Kedi-managed
  subagents work.
- **Home.** Hermes's home is a directory of the package's own, not `~/.hermes`.

Before it serves, the bridge checks itself against the protocol's conformance fixtures and
refuses to start when a declared capability fails.

## License

Apache-2.0 for the bridge. Hermes Agent is MIT, and is installed from its own repository.
