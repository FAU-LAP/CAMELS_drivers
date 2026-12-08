# Keysight InfiniiVision X-Series oscilloscopes

**Experimental v0.1.0; no hardware or CAMELS integration validation.**

Target model IDs: DSOX1202A, DSOX1202G, DSOX1204A, DSOX1204G, DSOX2002A, DSOX2004A, DSOX2012A, DSOX2014A, DSOX2022A, DSOX2024A, DSOX3012T, DSOX3014T, DSOX3022T, DSOX3024T, DSOX3032T, DSOX3034T, DSOX3052T, DSOX3054T, DSOX3102T, DSOX3104T, DSOX4022A, DSOX4024A, DSOX4032A, DSOX4034A, DSOX4052A, DSOX4054A, DSOX4104A, DSOX6002A, DSOX6004A, MSOX2002A, MSOX2004A, MSOX2012A, MSOX2014A, MSOX2022A, MSOX2024A, MSOX3012T, MSOX3014T, MSOX3022T, MSOX3024T, MSOX3032T, MSOX3034T, MSOX3052T, MSOX3054T, MSOX3102T, MSOX3104T, MSOX4022A, MSOX4024A, MSOX4032A, MSOX4034A, MSOX4052A, MSOX4054A, MSOX4104A, MSOX4154A, MSOX6002A, MSOX6004A.

Install with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA. Set the local channel in device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `peak_to_peak` | V | Peak-to-peak voltage on the selected analog channel |
| `frequency` | Hz | Frequency on the selected analog channel |

## Limitations

Scalar measurements only on manually configured analog channels. No acquisition initiation, trigger configuration, waveform arrays or digital channels. Readings are not synchronized. Configure voltage scaling and probe units correctly; voltage channels only. Error checking consumes one error entry after each query; use one controller per instrument. Mock tests do not establish device command acceptance.

## References

- https://www.keysight.com/us/content/lib/software-detail/driver/infiniivision-x-series-oscilloscope-ivi-instrument-drivers.html
- https://www.keysight.com/us/en/assets/9023-40025/miscellaneous/4k_X-Series_prog_guide.pdf
- https://www.manualslib.com/manual/1744505/Keysight-Technologies-Infiniivision-Dsox1204a.html

## Tests

`python -m pytest -q tests`
