# What the filter does

<!-- agent-hint
covers: the processing of one utterance, direct use from Python and the class reference
source: ovos_bandpass_transformer/__init__.py, test/test_bandpass.py
generated: no
verify: python3 docs/check_examples.py
see: runtime.md
-->

This page tells you what the plugin does to the audio.
It also shows how to use the class from Python.

## Filter a WAV file

The input file must hold 16-bit mono PCM audio.
The plugin does not check the format.

```python
import wave

from ovos_bandpass_transformer import BandpassAudioTransformer

with wave.open("utterance.wav", "rb") as source:
    params = source.getparams()
    pcm = source.readframes(params.nframes)

plugin = BandpassAudioTransformer({"sample_rate": params.framerate})
filtered, context = plugin.transform(pcm)

with wave.open("filtered.wav", "wb") as target:
    target.setparams(params)
    target.writeframes(filtered)
```

A direct call of `transform` filters the audio one time.

## Processing steps

`transform` does these steps for each utterance:

1. It returns empty input without a change.
2. It drops the last byte when the input has an odd number of bytes.
3. It reads the bytes as signed 16-bit samples.
4. It runs a Butterworth band-pass filter in second-order sections (`scipy.signal.sosfilt`). Each call starts the filter from rest.
5. It rounds each sample and limits it to the 16-bit range.

The output has the same number of samples as the input that the filter read.
The second value of the result is an empty dictionary, so the plugin adds no message context.

## Band edges

One filter pass attenuates each edge of the pass-band by 3 dB.

The plugin moves an edge in two cases, so that the filter design accepts it.
Half of the sample rate is the Nyquist frequency.

- A `high_hz` at or above the Nyquist frequency moves to just below it.
- A `low_hz` at or below 0 moves to just above 0.

A `low_hz` equal to or greater than `high_hz` raises `ValueError`.
The plugin does not move a `low_hz` that is too high.
A `low_hz` at or above the Nyquist frequency makes the filter design fail.

## Class reference

`ovos_bandpass_transformer.BandpassAudioTransformer` is a subclass of the `AudioTransformer` class of `ovos-plugin-manager`.
Its name is `ovos-audio-transformer-plugin-bandpass`, and its priority is `10`.

| Member | Signature | Result |
| :--- | :--- | :--- |
| Constructor | `BandpassAudioTransformer(config: Optional[dict] = None)` | A plugin with a filter designed for `sample_rate`. |
| `transform` | `transform(audio_data: bytes) -> Tuple[bytes, Dict]` | The filtered audio and an empty dictionary. |
| `feed_speech_utterance` | `feed_speech_utterance(chunk: bytes) -> bytes` | The filtered audio. |
| `default_config` | property | A dictionary of the four config keys and their defaults. |

The attributes `low_hz`, `high_hz`, `sample_rate` and `order` hold the configured values.
They do not show an edge that the filter design moved.

When `config` is `None` or empty, the class reads `mycroft.conf`.
When `config` has a key, the class uses `config` alone, and each other key gets its default.

---
[Home](index.md) · [Next →](runtime.md)
