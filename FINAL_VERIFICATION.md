# Final showcase verification - 2 January 2027

Runtime revision tested: `43eb7ed7b79114116ab4d16ee4c3d826f857fe61`. No runtime source changes during this final sign-off.

| Check | Result |
| --- | --- |
| Windows Python regression suite | 38/38 passed |
| Windows React/Jest suite | 7/7 passed |
| Windows and clean Linux production builds | Passed |
| Windows browser mission J2 to J3 | Completed; both junctions recommended L3; 28 seconds of demonstration time |
| Clean GitHub checkout, actual YOLOv8 CPU inference | All 9 bundled original-source clips processed |
| Multilingual offline WAV HTTP endpoints | Tamil, English and Hindi all HTTP 200 and non-silent |
| Stopped mission, stale advisory and zero-speed standby | Passed |
| Actual public-road operation | Not assessed; simulation only |

## Original video sample detections

The repository includes silent short excerpts from the three user-provided original traffic video sources, reused across three sample junctions. Full-length originals remain on the laptop. YOLOv8 samples frame 10; these are measured detection counts, not ground-truth accuracy.

| Sample junction | Low (L1) | Medium (L2) | High (L3) |
| --- | ---: | ---: | ---: |
| J1 | 3 | 7 | 26 |
| J2 | 3 | 7 | 26 |
| J3 | 3 | 7 | 26 |

## Additional real HTTP checks (clean Linux checkout, YOLO mode)

| Synthetic route or condition | Actual result |
| --- | --- |
| J2 to J3 (right) | L3, HIGH, simulated FORCE_GREEN_L3 |
| J3 to J2 (left) | L1, NORMAL, simulated PRIORITY_GREEN_L1 |
| J2 to J4 (straight) | L2, HIGH, simulated FORCE_GREEN_L2 |
| J4 without sample videos | All counts unknown; no selected lane; NO_ACTION |
| Zero speed; stopped mission | Standby |
| Stale audio request after stop | HTTP 409 |

Audio checks returned actual non-silent WAV responses with no paid calls: Tamil, English and Hindi. Physical speaker quality is not certified by automated tests. All signal recommendations, routing and ETA are illustrative, and the incident report does not claim measured time savings.

See [video sources and permissions](public-samples/README.md), [README setup](README.md), and [final screenshots](screenshots/).
## Windows device follow-up (2 January 2027)

Ran the lightweight simulation with actual offline eSpeak NG voice (YOLO counts were verified separately in the final release test). On the physical laptop browser, Tamil, English and Hindi all reached the visible Playing voice state; Stop voice displayed Voice stopped. The mission completed as expected. A local Windows audio diagnostic confirmed one input and one output device, successful default-output playback and 64,000 bytes of non-silent microphone PCM (no recording saved or shared). System volume and device preferences were left unchanged. Subjective acoustic speaker quality is not independently certified.

## Tamil pronunciation improvement (2 January 2027)

The user preferred neural Voice B after listening to both alternatives. The selected Piper Tamil model (speaker 2) supplies 11 complete local WAV clips, including lane-specific and no-known-lane announcements. The text exactly matches the recording; modelled numeric ETA remains visible on screen. The release does not require a new model download or inference on the laptop. English/Hindi eSpeak and all traffic/YOLO rules are unchanged. 41/41 backend regression tests passed, including 3 new Tamil audio and source-text checks. No paid voice calls.
