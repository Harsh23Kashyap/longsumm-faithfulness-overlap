# validate

`validate_primary.py <primary.json> <out.json>` rebuilds every count in the primary result from the released files, using the PROTOCOL.md text only. It imports nothing from src/ or scripts/, checks the 4 input sha256 values first and plants 8 corruptions that it must reject. Python standard library only.
