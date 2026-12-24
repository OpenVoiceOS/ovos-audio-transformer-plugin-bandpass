# ovos-audio-transformer-plugin-bandpass

An OpenVoiceOS audio transformer plugin that applies a Butterworth band-pass filter to 16-bit mono PCM speech before STT.
The package is `ovos_bandpass_transformer`.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_bandpass_transformer/__init__.py` | `BandpassAudioTransformer`, the config keys and the filter |
| `ovos_bandpass_transformer/version.py` | The version block that the release workflows write |
| `pyproject.toml` | Dependencies and the `opm.transformer.audio` entry point |
| `test/test_bandpass.py` | Tests of the filter |
| `docs/` | Pages, and `check_examples.py`, which compares them with the code |
| `.github/workflows/` | CI and release workflows. All except `conventional-label.yml` call `OpenVoiceOS/gh-automations` |

## Test and lint

`build-tests.yml` installs the package with the `test` extra and runs `pytest` on `test`.
The local commands for the same suite:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test
```

`lint.yml` runs `ruff check`. A ruff finding does not fail the job.
The local command needs an installed `ruff`:

```bash
ruff check .
```

The docs check needs only the standard library:

```bash
python3 docs/check_examples.py
```

## Rules that a test or a workflow enforces

- `test/test_bandpass.py`: a tone at 1000 Hz passes, and tones at 60 Hz and 7000 Hz are attenuated.
- `test/test_bandpass.py`: empty input returns `(b"", {})`, silence stays silent and a DC offset is removed.
- `test/test_bandpass.py`: an odd number of bytes does not raise, and the output stays in the 16-bit range.
- `test/test_bandpass.py`: `low_hz` above `high_hz` raises `ValueError`.
- `test/test_bandpass.py`: a `high_hz` near half the sample rate still gives a filter.

## Workflow checks

- `opm-check.yml` checks the plugin entry point.
- `license_check.yml` and `pip_audit.yml` check the dependencies.
- `repo-health.yml` and `release-preview.yml` read `ovos_bandpass_transformer/version.py`.

## Rules

- Do not edit `version.py`. The release workflows write it.
- A change of a config key, a default, the priority or the entry point name needs the same change in `README.md` and `docs/`.
