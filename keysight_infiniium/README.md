# Keysight Infiniium UXR oscilloscopes

**Experimental v0.1.0; no hardware or CAMELS integration validation.**

Target model IDs: UXR0104A, UXR0104B, UXR0134A, UXR0134B, UXR0164A, UXR0164B, UXR0204A, UXR0204B, UXR0254A, UXR0254B, UXR0334A, UXR0334B, UXR0404A, UXR0404B, UXR0402A, UXR0402B, UXR0504A, UXR0504B, UXR0502A, UXR0502B, UXR0594A, UXR0594B, UXR0592A, UXR0592B, UXR0704A, UXR0704B, UXR0702A, UXR0702B.

Install with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA. Set the local channel in device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `peak_to_peak` | V | Peak-to-peak voltage on selected analog channel |

## Limitations

Only listed UXR A/B models with legacy Infiniium command syntax are targeted. Infiniium 2026 command migration, EXR/MXR and other series, waveform arrays and triggering are deferred. Voltage units require correct instrument probe setup. Error checking consumes one error entry after each query; use one controller per instrument. Mock tests do not establish device command acceptance.

## References

- https://www.keysight.com/no/en/assets/9018-07723/programming-guides/9018-07723.pdf
- https://helpfiles.keysight.com/csg/89600B/Webhelp/Subsystems/products/content/prod_89600_with_infiniiumscopes.htm
- https://helpfiles.keysight.com/csg/d9300a/Help/Infiniium-PG/Content/Topics/Migration/SCPI_Differences.htm

## Tests

`python -m pytest -q tests`
