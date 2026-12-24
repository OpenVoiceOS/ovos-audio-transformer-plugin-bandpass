# Band-pass audio transformer

<!-- agent-hint
covers: the reading order of the pages
source: ovos_bandpass_transformer/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: filter.md, runtime.md
-->

The plugin attenuates low-frequency rumble and high-frequency hiss in recorded speech before speech-to-text.

The default pass-band is **300 to 3400 Hz**.

The [README](../README.md) gives the install command, the `mycroft.conf` section and the config keys.

| Page | What you get there |
| :--- | :--- |
| [What the filter does](filter.md) | The processing steps, a WAV file example and the class reference. |
| [Where the filter runs](runtime.md) | The programs that run the plugin, the order of transformers and the log lines. |
