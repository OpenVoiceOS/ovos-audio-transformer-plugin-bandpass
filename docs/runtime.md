# Where the filter runs

<!-- agent-hint
covers: the programs that run the plugin, the filter pass, the order of transformers and the log lines
source: ovos_bandpass_transformer/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: filter.md
-->

This page tells you which programs run the plugin and which audio they give to it.
It also tells you how to check that the plugin runs.

## Programs

Each program reads the `audio_transformers` section of the `mycroft.conf` on its own machine.
An `audio_transformers` list in the config of `hivemind-audio-binary-protocol` replaces the list of enabled plugins.
An empty list has no effect.

| Program | First release with filtered STT audio | Audio that the plugin filters |
| :--- | :--- | :--- |
| `ovos-dinkum-listener` | 0.11.4a1 | The recorded utterance, after the end of the command. |
| `ovos-stt-http-server` | 0.25.1a3 | The audio of each transcription request. |
| `hivemind-audio-binary-protocol` | 2.2.0a1 | The audio of each STT request from a satellite. |

The microphone stream of a HiveMind satellite does not pass through the plugin.

Set `sample_rate` to the rate of the audio that the program gets.
The plugin does not read the rate of a request.
With a different rate, the band edges move in proportion.
For example, the default settings on 48000 Hz audio give a band of 900 to 10200 Hz.

Enable the plugin on one side only.
When a device and a server both enable it, the audio passes through the filter on each side.

## One filter pass

The `ovos-plugin-manager` transformer runner calls `feed_speech_utterance` and then `transform`.
Only `transform` filters the audio.
The plugin does not change `feed_speech_utterance` of the base class, which returns the audio as it is.

```mermaid
flowchart LR
  audio[Recorded utterance] --> filter["transform: filter"]
  filter --> stt[STT]
```

Each edge of the pass-band thus loses 3 dB.

## Limits in the listener

- The wake word engine gets unfiltered audio.
- The voice activity detector finds the end of the command in unfiltered audio.
- The saved utterance recordings hold unfiltered audio.
- A streaming STT plugin (`StreamingSTT`) transcribes the audio that it got during the recording. It ignores the filtered audio.

## Order and disable

The plugin has priority `10`.
The runner starts with the lowest priority number.
An `order` list in `audio_transformers` replaces the priorities.
The runner does not run a plugin that is not in that list.

To disable the plugin and keep its settings, add `"active": false`:

```json
{
  "audio_transformers": {
    "ovos-audio-transformer-plugin-bandpass": {
      "active": false
    }
  }
}
```

## Check that it runs

The runner writes this line at `INFO` level when it loads the plugin:

```text
loaded audio transformer plugin: ovos-audio-transformer-plugin-bandpass
```

With the default settings, the plugin writes this line at `DEBUG` level for each utterance that is not empty:

```text
band-pass [300-3400 Hz, order 4] filtered <number> bytes of 16000 Hz audio
```

A `low_hz` that is not below `high_hz` stops the load.
The runner then writes `Failed to load audio transformer plugin: ovos-audio-transformer-plugin-bandpass` and runs without the plugin.

---
[← Prev](filter.md) · [Home](index.md)
