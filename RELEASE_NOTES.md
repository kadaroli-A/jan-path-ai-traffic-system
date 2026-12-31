# JAN-PATH local showcase candidate — 25 December 2026

Base: GitHub main 459d3104b11a643866720d27f8cf8cd78a2a4407.

## Changes
- Validate route identifiers, coordinate bounds and speed before storing a mission.
- Advance synthetic positions using speed and a documented 20× acceleration; reject stale recommendations after a route update.
- Fixed J2/J3 map coordinates and zero-distance route drawing; removed stale dashboard recommendation on network failure. Serialized polling with retry and stop/replay controls.
- Stable sample counts show why a quiet incompatible lane cannot be recommended.
- Report retains each junction visit, including the same lane at different junctions, and no-recommendation cases. Actual time saved is intentionally null.
- Removed fabricated vehicle-class distributions and ambiguous live detection language. TTS/YOLO are optional, off by default. No hardware integration.
- Single-window local demo uses FastAPI and the production React bundle.

## Verification
- 30 Python unittest tests passed (21 baseline + 9 regressions).
- 6 React/Jest tests passed (2 suites).
- Production React build with same-origin /api compiled.
- Actual HTTP smoke: served React bundle/CSS, ran J2 then J3, recorded L3 at both, 2 traversed junctions, 1 high urgency, completion and stop/replay passed. One accelerated run lasted 28 seconds; this is demo time, not travel-time savings.

## Windows verification - 27 December 2026
- All 30 backend and 6 frontend regression tests passed again in the original Windows project folders; same-origin production build compiled.
- Real laptop Chromium verified J2 then J3 (L3 for both), completed report (2 traversed and 2 recommendations), stop/replay, and map tiles. The separately served original frontend and backend also completed the mission with no browser console errors.
- 390px responsive viewport had no horizontal overflow; this is not a physical phone test. Network loss/recovery is covered by the frontend regression test.
- Real cloud voice, sample video integration, and public hosting remain unverified. The verified mode uses text advisories and simulated counts, not real signal control.

## Launch the delivered ZIP (prebuilt)
1. Extract the ZIP.
2. Open a terminal in JAN-PATH and run `python -m pip install -r requirements-demo.txt`.
3. Run `python -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000`.
4. Open http://127.0.0.1:8000. The synthetic route starts; use Stop simulation and Start / replay.
5. Follow the checklist: J2/L3 (L1=0 excluded), J3/L3 high urgency, completed report with 2 traversed and no measured time savings. Verify a disconnect clears the last lane, then retry; verify mobile layout and offline map fallback.

The delivered ZIP contains the prebuilt /api React assets. Use README.md to develop or rebuild.

## Offline voice verification - 27 December 2026
- Optional checksum-verified eSpeak NG 1.52.0 was extracted locally (not bundled). Actual API returned non-silent WAV for Tamil, English and Hindi, and all three completed playback in the real laptop browser. Stop voice and Stop simulation cleared audio and advisory; the original separate dashboard also completed Tamil playback. No paid API was used.
- 34 Python tests and 7 frontend tests passed; the production build compiled. The earlier cloud voice remains optional and unverified.

## GitHub clean-checkout verification — 31 December 2026

- Verified the latest published implementation commit `9f98321051d72e9b8d14577e6afe5437def4b7fd` from a fresh Git checkout. No runtime changes were needed.
- Python unittest: 34/34; React/Jest: 7/7 across three suites. Pinned frontend dependencies installed with `npm ci`; some maintained-version/deprecation warnings remain in the historical React Scripts toolchain.
- Same-origin production React build compiled, and the actual loopback HTTP smoke loaded both frontend assets, completed J2 → J3 with L3/L3, two traversed junctions, one high urgency, null actual time saved and stop/replay passing. Demo elapsed time was 28 seconds, not measured road travel saving.
- Real eSpeak NG 1.52.0 installed temporarily outside the checkout in Linux returned non-silent WAVs for all three current advisory languages (Tamil 10.81 s, English 7.75 s, Hindi 8.24 s) and rejected stale audio after stop (HTTP 409). No cloud provider was contacted. Physical Windows playback was last verified on 27 December; no fresh laptop/Android synchronization or real-road/public-hosting verification is asserted.
- Updated the primary and frontend README, marked old voice-fallback documents as historical, and ignored local virtual environments, environment variants and generated advisory audio. No existing tracked checkpoint or source code was removed, and no external binary or generated build was committed.
