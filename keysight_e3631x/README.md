# Keysight E36300 triple-output power supply

**Experimental development candidate — not CAMELS integration or hardware validated. Do not connect a DUT before review and validation.**

Target model IDs: E36311A, E36312A, E36313A

## Scope and usage

Select physical channel 1–3. Setpoints can only be written with all outputs off, and are limited to nominal independent-output ratings. E36311A channel 3 is negative. Configure independent/tracking/series/parallel modes manually and check every channel setpoint on the front panel before enabling anything. Remote output ON intentionally rejected pending hardware validation. Writing output=False disables ALL three outputs, regardless of selected channel. No auto-enable or auto-shutdown; physical outputs can persist if communication fails.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/br/pt/assets/9018-04577/programming-guides/9018-04577.pdf
- https://www.manualslib.com/manual/1275336/Keysight-E36300-Series.html
- https://www.testequity.com/category/Power-Supplies/DC-Power-Supplies/Multiple-Output-Power-Supplies/25879-1-E36311A

No reset on connection. The command layer checks and consumes one SCPI error after each transaction; existing queued errors are surfaced. Tests use synthetic responses and do not establish firmware compatibility.
