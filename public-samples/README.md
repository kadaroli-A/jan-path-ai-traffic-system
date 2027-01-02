# Original JAN-PATH demo footage

This bundled set uses the same three original traffic sources selected for the project, not the alternate samples used in the previous release. The project owner confirmed permission to redistribute these clips on 2 January 2027. The clips are the first approximately 0.8 seconds of the original footage: silent, video stream copied without re-encoding, container metadata removed. Full original local videos remain unchanged. YOLOv8n CPU inference on the tenth frame of each bundled excerpt returned **3, 7, 26** vehicles; these counts are observed, not hardcoded. Each density sample is reused for J1, J2 and J3.

| Lane files | Source information | Actual count |
|---|---|---:|
| `j1_lane1.mp4`, `j2_lane1.mp4`, `j3_lane1.mp4` | Original low-traffic clip supplied by project owner; download metadata identifies YouTube. Original creator URL not retained. | 3 |
| `j1_lane2.mp4`, `j2_lane2.mp4`, `j3_lane2.mp4` | Original medium-traffic clip supplied by project owner, Pexels video 18437773 ([source](https://www.pexels.com/video/18437773/)). | 7 |
| `j1_lane3.mp4`, `j2_lane3.mp4`, `j3_lane3.mp4` | Original high-traffic clip supplied by project owner; original source metadata not retained. | 26 |

The source footage is third-party material and is not claimed as work created by the project. No additional media license is granted by this repository; respective source rights and attribution requirements remain applicable. The previous openly licensed alternative set is preserved in Git history at commit `91886c2` with attribution. All bundled excerpts are silent. They are demo inputs, not footage of the simulated Chennai junctions, and are not a live camera feed.

Run `python scripts/run_local_yolo.py --public-samples` to explicitly select these excerpts. A fresh clone also selects them automatically if the original full-length files are absent. Existing laptop installations continue using the original full-length local videos by default.
