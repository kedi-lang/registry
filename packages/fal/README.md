# fal for Kedi

[fal](https://fal.ai) image and speech endpoints as Kedi models. Select one with `> model: fal/<endpoint>`
on Kedi's Pydantic AI or LangChain adapter.

## Install

```console
kedi add fal
```

Kedi installs `kedi-fal==0.1.1` into the Python interpreter running the command. It needs
Kedi 0.2.2 or later. Set `FAL_KEY` to your fal API key; keys belong in the environment, never
in `.kedi` source.

## Use

```kedi
> import: media
> import: fal
> adapter: pydantic
> model: fal/flux/schnell
[cat: Image] << Draw a cat in a paper boat.
```

The text after `fal/` is a fal endpoint id without its `fal-ai/` owner, which nearly every
endpoint has: `fal/flux/schnell` is fal's `fal-ai/flux/schnell`. Write another owner's endpoints
whole, such as `fal/bria/text-to-image/3.2`. kedi-fal reads the endpoint from fal's public model
catalog when a program selects it. A mistyped endpoint, a video model, or a setting the endpoint
does not take is refused before any paid request.

| Endpoint category | Pydantic AI (`FalModel`) | LangChain (`ChatFal`) |
| --- | --- | --- |
| text-to-image, image-to-image | `[x: Image] <<` | `[x: Image] <<` |
| text-to-speech, text-to-audio | `[x: Audio] <<` | `[x: Audio] <<` |

Speech takes the endpoint's voice from `> settings:`:

```kedi
> import: media
> import: fal
> adapter: pydantic
> model: fal/kokoro/american-english
> settings:
  voice: af_heart
[greeting: Audio] << Welcome aboard.
```

A speech endpoint whose catalog entry lists a `/stream` route (xAI TTS, ElevenLabs, MiniMax)
also streams `[x: Stream[Audio]] <<`. Chunks arrive as the endpoint speaks, about a second after
the request:

```kedi
> import: media
> import: fal
> adapter: pydantic
> model: fal/xai/tts/v1
[speech: Stream[Audio]] << Read the release notes aloud.
> loop [chunk]: `speech`:
  `player.write(chunk.data)`
```

A stream asks for 24 kHz PCM where the endpoint offers PCM, and otherwise streams MP3 slices.
It is one request. Ending it early closes the connection, and an endpoint without a stream
route is refused before any request.

An image attached to the prompt goes to an image-to-image endpoint as its input image:

```kedi
> import: media
> import: fal
> adapter: pydantic
> model: fal/flux-kontext/dev

@hat(photo: Image) -> Image:
  [edited: Image] << Give <<photo>> a sailor hat.
  = `edited`
```

## Settings

| Setting | Meaning |
| --- | --- |
| `seed` | the endpoint's seed |
| `timeout` | seconds to wait for the job (default 300); the job is cancelled after it |
| `voice` | a speech endpoint's voice |
| `image_size` | an image endpoint's size, such as `square_hd` or `landscape_16_9` |
| `num_inference_steps` | an image endpoint's step count |
| `guidance_scale` | an image endpoint's guidance scale |

## Requests and charges

- **Each call submits its job once.** fal's Python client retries submissions on its own, which
  can run and bill a job twice after a dropped connection. kedi-fal sends the submission itself,
  once. A submission fal rejects before running (429, an overloaded service) is reported with
  its HTTP status, so Kedi's retry policy and a `> budget:` request limit decide whether to try
  again.
- **A dropped connection after sending** is reported, not retried: fal may have accepted the job.
- **A job past its timeout is cancelled.** fal may still bill a job that had already started.
- **Spend cap.** Set `KEDI_FAL_MAX_SPEND_USD` to cap what one process spends. Each request reads
  its endpoint's unit price first and is refused when the running total would pass the cap.
  Per-megapixel and per-1000-character prices are counted at an upper bound (rounded up; an image
  without a size counts as 1024x1024). The cap fails closed: while it is set, an endpoint whose
  price cannot be read, or that is charged per a unit kedi-fal cannot estimate before the request
  (seconds, say), is refused.

## License

Apache-2.0. Source: [kedi-lang/kedi-fal](https://github.com/kedi-lang/kedi-fal).
