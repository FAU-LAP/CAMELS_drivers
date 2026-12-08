# Keysight E4990A impedance analyzer

**Experimental development candidate — not CAMELS integration or hardware validated. Do not connect a DUT before review and validation.**

Target model IDs: E4990A

## Scope and usage

Configure channel 1 and trace 1, a frequency sweep (LIN/LOG/SEGM), safe stimulus, DC bias off, calibration and fixture manually. The local sweep_point setting selects a 1-based index into the configured sweep. Each measurement changes trace 1 parameter, triggers an entire sweep and reads that point; readings are not simultaneous. The frequency channel reports the configured stimulus at that index. Do not run with a connected DUT before validating stimulus/bias and trigger configuration. Bias and RF power control and array export are deferred.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://helpfiles.keysight.com/csg/e4990a/programming/command_reference/calculate/calc_data_fdat.htm
- https://helpfiles.keysight.com/csg/e4990a/programming/command_reference/calculate/calc_par_def.htm
- https://helpfiles.keysight.com/csg/e4990a/programming/command_reference/sense/sens_freq_data.htm
- https://helpfiles.keysight.com/csg/e4990a/programming/command_reference/trigger/trig_sing.htm

No reset on connection. The command layer checks and consumes one SCPI error after each transaction; existing queued errors are surfaced. Tests use synthetic responses and do not establish firmware compatibility.
