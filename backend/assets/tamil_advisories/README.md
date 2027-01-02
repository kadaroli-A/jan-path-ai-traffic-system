# Offline Tamil neural announcement assets
Whole-sentence synthetic recordings for the JAN-PATH simulation. User-selected Voice B uses speaker ID 2 (taf_03219) from the exact checksum-pinned model. The clips are normalized at generation, not synthesized on the laptop. The precise
modelled ETA stays on-screen; Tamil audio provides the correct lane-specific
guidance without reading rapidly changing raw numerals. No real traffic control.

Model: [Piper Tamil India google medium](https://huggingface.co/rhasspy/piper-voices/tree/main/ta/ta_IN/google/medium).
The model card identifies [OpenSLR 65](https://openslr.org/65/) as the training
dataset, licensed CC BY-SA 4.0 International. These synthesized clips are
distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
with attribution to the original dataset contributors and Piper model authors.
The model itself is not bundled. See `scripts/generate_tamil_advisories.py` for
the exact pinned model/config checksums and generation settings.
