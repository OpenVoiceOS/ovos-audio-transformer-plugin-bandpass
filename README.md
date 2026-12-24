# ovos-audio-transformer-plugin-bandpass

<!-- agent-hint
covers: what the plugin does, the install, the mycroft.conf section, the config keys and one Python example
source: ovos_bandpass_transformer/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

This [OpenVoiceOS](https://github.com/OpenVoiceOS) audio transformer plugin filters recorded speech before speech-to-text (STT).
It is a Butterworth band-pass filter, so it attenuates the audio below and above a pass-band.
The default pass-band is 300 to 3400 Hz, the telephone speech band.
Use it when your recordings hold low-frequency rumble or high-frequency hiss.
The filter also attenuates the part of the voice that is outside the band.

## Install

```bash
uv pip install --prerelease=allow ovos-audio-transformer-plugin-bandpass
```

The command needs `--prerelease=allow` because the stable release of the plugin requires `ovos-plugin-manager` below 3.0.0.
The latest prerelease does not have this limit.

Install the plugin in the environment of the program that runs it.
With `ovos-dinkum-listener`, use release 0.11.4a1 or a later release.
These releases are prereleases, and the command above does not install them.
An earlier listener release does not send the filtered audio to STT.

## Configuration

Add the plugin to the `audio_transformers` section of `mycroft.conf`, then restart the program.

```json
{
  "audio_transformers": {
    "ovos-audio-transformer-plugin-bandpass": {
      "low_hz": 300,
      "high_hz": 3400,
      "order": 4,
      "sample_rate": 16000
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `low_hz` | `300.0` | Lower edge of the pass-band, in Hz. |
| `high_hz` | `3400.0` | Upper edge of the pass-band, in Hz. |
| `order` | `4` | Order of the Butterworth filter design. A higher value gives a steeper edge. |
| `sample_rate` | `16000` | Sample rate of the audio, in Hz. The plugin does not read it from the audio. |

An empty object, `{}`, also enables the plugin.
The edges and the order then get their defaults.
The `sample_rate` then comes from `listener.sample_rate` when that key is set.

With the `ovos-plugin-manager` transformer runner, the plugin filters each utterance two times.
The band edges thus lose 6 dB, not 3 dB.
[Where the filter runs](docs/runtime.md) gives the details.

## Example

This code filters one second of silence.
The input is 16-bit mono PCM.

```python
from ovos_bandpass_transformer import BandpassAudioTransformer

plugin = BandpassAudioTransformer({"low_hz": 300, "high_hz": 3400, "sample_rate": 16000})

silence = b"\x00\x00" * 16000
filtered, context = plugin.transform(silence)

assert len(filtered) == len(silence)
assert filtered == silence
assert context == {}
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [What the filter does](docs/filter.md) | The processing steps, a WAV file example and the class reference. |
| [Where the filter runs](docs/runtime.md) | The programs that run the plugin, the order of transformers and the log lines. |
| [Audio transformers (OVOS technical manual)](https://openvoiceos.github.io/beta-technical-manual/audio-transformers/) | How audio transformers fit in the voice process. |

## Related projects

- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) loads audio transformer plugins through the `opm.transformer.audio` entry point.
- [ovos-audio-transformer-plugin-speechbrain-langdetect](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect) is an audio transformer plugin for language detection.

## License

Apache-2.0. See [LICENSE](LICENSE).
