# Keysight Trueform waveform generator

**Experimental development candidate — not hardware or CAMELS integration validated. Do not use on a connected DUT before review and validation.**

Target model IDs (not verified compatibility): 33509B, 33510B, 33511B, 33512B, 33519B, 33520B, 33521B, 33522B, 33521A, 33522A, 33611A, 33612A, 33621A, 33622A

## Scope

Select channel 1 or 2 in CAMELS; one physical channel per device instance. Do not configure multiple instances of the same VISA resource simultaneously.
With output OFF, explicitly set waveform, load (ohms or INF), frequency, amplitude (Vpp), and offset before enabling output. Output=0 must be scheduled at the end. No automatic shutdown or arbitrary waveform upload. Model-specific limits are enforced by instrument firmware, not this driver.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/br/pt/assets/7018-04850/configuration-guides/5992-0808.pdf
- https://www.manualslib.com/manual/4033578/Keysight-Trueform-Series.html

Commands are based on the referenced family guides; newer model firmware compatibility remains unverified. The driver consumes one SCPI error after each transaction; existing queued errors will be surfaced rather than silently cleared. No instrument reset on connection.

**Output safety:** software checks are not a safety interlock. Output state may persist across communication errors, protocol cancellation, or application exit. Plan an explicit output-off end step, and verify physical output state independently. Do not rely on this experimental driver to protect a DUT.
