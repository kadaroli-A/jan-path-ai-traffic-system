# Redistributable JAN-PATH video sample pack

These are **alternative** prerecorded traffic examples. They are not Kadar's original local 3/7/26 clips and are not footage of the simulated Chennai junctions. On 2 January 2027 the tenth-frame YOLOv8n CPU detector returned low=2, medium=6, high=11 on these 30-frame, 640x360, 24 fps silent excerpts. Counts are measured by the model, not embedded or hardcoded. Identical density examples are reused at J1/J2/J3. All source audio was removed; the excerpts were resized and encoded as MP4 for this academic demo.

| Files | Source and credit | License | Edit |
|---|---|---|---|
| `j1_lane1.mp4`, `j2_lane1.mp4`, `j3_lane1.mp4` | [NYC congestion pricing - cars cross after midnight 2](https://commons.wikimedia.org/wiki/File:NYC_congestion_pricing_-_cars_cross_after_midnight_2.webm), Legoktm (own work) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Brief segment near 6.7 seconds; resized, silent, re-encoded |
| `j1_lane2.mp4`, `j2_lane2.mp4`, `j3_lane2.mp4` | [Street traffic](https://commons.wikimedia.org/wiki/File:Street_traffic.webm), [YouTube Editor](https://www.youtube.com/user/Editor); license reviewed by McZusatz | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | First 30 decoded frames; resized, silent, re-encoded |
| `j1_lane3.mp4`, `j2_lane3.mp4`, `j3_lane3.mp4` | [Rush hour in Nairobi](https://commons.wikimedia.org/wiki/File:Rush_hour_in_Nairobi.webm), New York-air (own work) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | First 30 decoded frames; resized, silent, re-encoded |

The video excerpts remain under their respective source licenses; source authors do not endorse this project. The original project-local videos were not published because standalone public redistribution rights were not established. The code and synthetic mission are separate from these media licenses. No live surveillance, real signal control, or performance accuracy claim is made.

Run `python scripts/run_local_yolo.py --public-samples` to explicitly use this pack. A fresh clone also selects it automatically when original sample files are absent.
