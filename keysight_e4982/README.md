# Keysight E4982 RF LCR meter

**Experimental development candidate — not CAMELS integration or hardware validated. Do not connect a DUT before review and validation.**

Target model IDs: E4982A

## Scope and usage

Configure the active table, its frequency points, oscillator level, calibration and fixture on the instrument. The measurement point selects an existing table row; this does not program the actual frequency. The driver forces single-point mode, parameter 1 display ON and BUS trigger. Each scalar read is a new acquisition. Other enabled parameters/monitor fields are ignored. No list programming.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://helpfiles.keysight.com/csg/e4982a/programming/command_reference/fetch/_fetc.htm
- https://helpfiles.keysight.com/csg/e4982a/programming/command_reference/ieee/_trg.htm
- https://helpfiles.keysight.com/csg/e4982a/programming/command_reference/calculate/_calc_par_1_4_form.htm
- https://helpfiles.keysight.com/csg/e4982a/programming/command_reference/source/_sour_list_stat.htm

No reset on connection. The command layer checks and consumes one SCPI error after each transaction; existing queued errors are surfaced. Tests use synthetic responses and do not establish firmware compatibility.

- https://helpfiles.keysight.com/csg/e4982a/programming/remote_control/sample_programs/retrieving_results_using_trg_(ascii).htm
