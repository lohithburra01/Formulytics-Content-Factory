# Race recreation: positional data research

Date: 2026-11-25. Goal: show where every car is on track at any moment (especially during overtakes). Build it within about 1 hour of a session ending, on one laptop, every race weekend, without heavy deep learning or OpenCV pipelines.

**Project constraint, set by the user:** the official Position.z X/Y feed (served through FastF1, OpenF1 and the official archive) is map-matched. Every car is snapped onto one path. The user's own work found 73 laps within 3 cm of each other. The pipeline must **never** use that X/Y, not even for distance along the track. The only thing that may come from Position.z is elevation (z). This file describes Position.z only to explain why it is unusable.

Citations look like [S#] and point to the Sources list at the end. **UNVERIFIED** marks a claim I could not confirm from a primary source. **Estimate** marks my own arithmetic or engineering judgement.

---

## TL;DR

1. **There is one upstream source.** FastF1 and OpenF1 both read the official F1 live-timing service at livetiming.formula1.com: the SignalR Core stream live, plus the `/static/` archive after a session [S1][S2][S5]. Neither one records video. There is no public lateral or racing-line position anywhere in this feed. OpenF1's own docs say its location data "lacks details about lateral placement" [S6].
2. **Access changed in 2025-2026.**
   - FastF1 v3.7.0 (28/11/2025) moved to the new authenticated live endpoint [S3].
   - FastF1 v3.9.0 (24/10/2026) says "Formula 1 added a requirement for authentication to their data APIs in October 2026". FastF1 now needs an **F1 TV Access (or higher) login for most features**. Tokens expire after about 4 days [S4].
   - Budget for an F1 TV Access subscription (about $29.99/yr [S20]) and re-logging in every weekend.
3. **The best independent position source is CarData speed integrated over time, anchored to timing events.** FastF1 computes `Distance` purely as `Speed/3.6 * dt` from CarData, with no X/Y involved [S7]. Speed arrives at about 240 ms intervals (about 3.7-4 Hz) [S1][S6].
   - Anchors: lap line crossings and sector times from TimingData [S8].
   - Cross-check: the race "gap to car ahead" in seconds [S6][S8].
   - This gives distance along the lap with no X/Y. Estimated accuracy is about 2-10 m between anchors.
4. **The physical timing system has about 25 loops per circuit, timestamped to 0.0001 s** [S9]. However, the public per-mini-sector data is only a status colour, and OpenF1 says **segments are unavailable during races** [S6]. For race overtakes, the public anchors are therefore only S/F plus 2 sector lines per lap, plus speed-trap speeds.
5. **Formula Addict:** I could not verify how it makes its videos (UNVERIFIED). I found only an X/Twitter account sharing third-party 3D models [S21]. Two kinds of recreation are documented elsewhere:
   - Open-source "race replay" tools that plot the FastF1 X/Y feed [S22][S23]. This is the approach the user rejects.
   - Hand-made recreations that reshoot or match broadcast footage frame by frame [S24].
6. **The Red Hat / Kafka demo uses the EA/Codemasters F1 2021 video game's UDP output, not real races** [S11][S12]. It has no value for real-race positions.
7. **F1 TV terms (clause 9.2) forbid** the following [S19]:
   - copying, recording, downloading or storing any part of the service
   - text/data mining and scraping
   - tampering with or using its timing data
   - non-personal or commercial use

   Any video- or OCR-based extraction from F1 TV, or commercial use of its timing data, is a legal risk. Broadcast-derived methods should be treated as manual reference only.
8. **Recommended pipeline (no X/Y):**
   - Longitudinal position from speed integration, rescaled between timing anchors.
   - Overtakes detected from Position/interval changes in TimingData.
   - Lateral position synthesised from rules: the optimal racing line plus a side-by-side offset, with the side picked by a 30 s manual look at the replay per overtake.
   - Latency: roughly the archive delay (about 30 min, UNVERIFIED) plus a few minutes of CPU on a laptop.

---

## 1. Where FastF1 and OpenF1 get their data

### 1.1 Upstream service
- **FastF1 static archive:** the base URL is `https://livetiming.formula1.com` (plus a mirror at `livetiming-mirror.fastf1.dev`). The path pattern is `/static/YYYY/YYYY-MM-DD_Weekend_Name/YYYY-MM-DD_Session_Name/<Topic>.jsonStream` [S1].
- **FastF1 live client:** it connects to `wss://livetiming.formula1.com/signalrcore`, negotiating at `/signalrcore/negotiate`. It passes an F1 TV token through `access_token_factory`. There is a `no_auth` option that "may only work for some sessions or may only return empty or partial data" [S2].
- **FastF1 auth module:** it "sends the F1TV subscription token as Bearer token to livetiming.formula1.com". It is mounted on the livetiming URL for all HTTP requests, including archive fetches [S5][S7b].
- **OpenF1:** its live ingestor wraps a fork of the FastF1 live-timing module (`br-g/fastf1-livetiming`). It passes `--auth` when an `F1_TOKEN` env var is set [S13]. Its site says only that data is "aggregated from public sources" [S14].
  - Live data costs €9.90/month (Sponsor tier).
  - Data is "live" from 30 min before a session until 30 min after it ends. After that it is free as historical data [S14].
  - This explains the 401s the user saw during weekends.
- **Video:** neither project records or serves video. FastF1's topic list contains only JSON timing/telemetry topics (`AudioStreams` and `ContentStreams` are metadata/links) [S1]. OpenF1 serves only JSON data endpoints [S6].

### 1.2 Topics (from the FastF1 source)
These are all in FastF1 `_api.py` [S1]:
- SessionInfo, SessionData, ArchiveStatus, Heartbeat, AudioStreams, DriverList, ExtrapolatedClock
- RaceControlMessages, SessionStatus, TeamRadio, TimingAppData, TimingStats, TrackStatus, WeatherData
- **Position.z**, **CarData.z**, ContentStreams, **TimingData**, LapCount, ChampionshipPrediction, Index

The live client also subscribes to TopThree and RcmSeries [S2]. Topics ending in `.z` are base64-encoded raw-deflate JSON (`zlib.decompress(..., -zlib.MAX_WBITS)`) [S1].

### 1.3 Rates and units
| Topic | Content | Rate | Units / notes |
|---|---|---|---|
| CarData.z | RPM (ch 0), Speed (2), nGear (3), Throttle (4), Brake (5), DRS (45; "no longer included in 2026") | "(usually) 240 ms" [S1]; "about 3.7 Hz" [S6] | Speed in km/h. Throttle 0-100. Brake is boolean (OpenF1 gives 0/100) |
| Position.z | X, Y, Z, Status OnTrack/OffTrack | "(usually) 220 ms" [S1]; "about 3.7 Hz" [S6] | Integers. "Starting from 2020 the coordinates are given in 1/10 meter" [S1]. OpenF1: origin "appears to be arbitrary", "lacks details about lateral placement" [S6] |
| TimingData | Sector times, lap times, speed traps I1/I2/FL/ST, Position, GapToLeader, IntervalToPositionAhead, Segments | Event-driven; FastF1 gives no rate [S8]. OpenF1 intervals update "approximately every 4 seconds", races only [S6] | Gaps are in seconds [S8]. Segment status codes: 2048 yellow, 2049 green, 2051 purple, 2064 pit. **Segments are unavailable during races** [S6] |

FastF1 recommends using the UTC `Date` column rather than the `Time` column, because `Time` "is inaccurate, with duplicate values" [S1].

### 1.4 Why Position.z X/Y is unusable for this project
- **The user's own measurement:** all cars are snapped to one path, 73 laps within 3 cm. It carries no racing line and no width.
- **OpenF1 independently documents the same problem:** "approximate location", "lacks details about lateral placement" [S6].
- **Off-limits rule:** do not use it for lateral position, for longitudinal position, or for distance along the track. Only Z (elevation) may be used.

### 1.5 Static archive availability after a session
- No official figure exists (**UNVERIFIED**).
- TracingInsights, a downstream FastF1-based project, refreshes about 30 min after each session to let timing "finalize" [S15]. That is a planning estimate, not a guarantee.
- FastF1's own live client records during the session, and the saved file can be parsed as soon as the session ends [S16]. That gives near-zero latency if you record live with an F1 TV token.

### 1.6 F1 TV Pro live timing and driver tracker
- The F1 TV Pro page lists live timing (lap times, weather, tyres, strategy), onboard cameras on all 22 cars, and full session replays [S20]. It does not describe a driver tracker or data channel.
- undercut-f1 says that since the 2025 Dutch GP the free feed no longer publishes some data. The "Driver Tracker (live position of each car)" now needs an F1 TV token [S17].
- This implies the F1 TV tracker is the same Position feed, just gated (**UNVERIFIED** that it is identical, but there is no evidence of any extra lateral data).
- The official timing engineer says F1 uses GPS to calculate car position because it "gives us more granularity than the timing loops" [S9]. That GPS-derived position is what feeds the map-matched Position topic (**UNVERIFIED** link). No raw GPS is published.

---

## 2. How creators recreate races and overtakes

- **Formula Addict:** **UNVERIFIED.**
  - Web searches (YouTube, Instagram, TikTok, Patreon, general) found no description of its tools or data.
  - The only hit was the X account @Formuladdict reposting a 3D concept model credited to another creator [S21].
  - Reddit could not be searched (the domain is blocked for this tool).
  - Recommended next step: read the channel's own video descriptions or ask the creator directly.
- **Telemetry replay tools (they use the rejected X/Y feed):**
  - IAmTomShaw `f1-race-replay` loads FastF1 telemetry. Its README admits the safety car is "simulated based on the race leader's position" because the API has no SC GPS. It also says the leaderboard is "inaccurate for the first few corners" because of telemetry inaccuracies [S22].
  - FraserTarbet `F1Tracer` animates FastF1 data with pyglet. It shows both a jumpy raw trace and a filtered trace that "drifts from the line" [S23].
  - Both are exactly the X/Y approach this project rejects.
- **Hand-made from broadcast footage:**
  - Stop-motion Lego creators do "a frame-by-frame reshoot of the highlights reels that F1 posts on YouTube" [S24].
  - A Cinema 4D creator reported analysing F1 TV footage frame by frame to get car pacing right (search-result summary only, **UNVERIFIED**; page not retrievable).
  - This is the evidenced method for lateral and side-by-side accuracy: hand animation matched to video.
- **Official F1 / AWS graphics:**
  - Track Pulse consolidates timing, sensor data, team radio and race control for the F1 production team [S18].
  - F1 Insights graphics are produced inside F1 and are not a public data product [S18].
  - No public position output exists.

---

## 3. Red Hat / Kafka / Confluent F1 workflows

The article the user linked is Red Hat Developers, 2022-04-28, "Process Formula 1 telemetry with Quarkus and OpenShift Streams for Apache Kafka" [S11].

- **Data source: the video game, not real races.** The article says "getting access to real Formula 1 telemetry data is not easy". It uses the **Codemasters/EA F1 2021 game**, which broadcasts telemetry for all cars over UDP (for example from an Xbox) [S11].
- **Decoder:** a Java library by the author, `ppatierno/formula1-telemetry`, using the 2020 packet format [S12].
- **Pipeline:** Apache Camel ingests the packets into Kafka topics in three forms [S11]:
  - raw packets
  - aggregated per-driver data (car status, telemetry, motion, lap data)
  - events (speed traps, best lap)
- **Code:** `ppatierno/formula1-telemetry-kafka` and `ppatierno/formula1-telemetry-rhosak` [S11].
- **Position data:** this comes from the game's Motion packet (per-car `m_worldPositionX/Y/Z`, world-space metres [S25]) and LapData (`m_lapDistance` / `m_totalDistance` in metres [S26]).
  - Rate is "as specified in menus" [S26]. The commonly cited menu range is 10-60 Hz (**UNVERIFIED**: the EA F1 25 spec page returned 403 [S27]).
- **Value for real-race positions: none.** Kafka is only a transport. The positions are those of game cars driven in the game. The only transferable idea is the architecture of streaming plus per-driver aggregation, which is overkill for a single laptop.
- **Confluent:** **UNVERIFIED.** No separate Confluent F1 workflow was researched in depth. Any such demo would be one of the same two patterns: EA UDP, or the same livetiming feed.

---

## 4. Other legitimate position sources

- **MultiViewer (multiviewer.app):**
  - Unofficial ("not associated in any way with the Formula 1 companies").
  - Uses "real-time telemetry from the cars, together with timing data" [S10].
  - Its track map follows every car [S28]. Its Race Trace gaps come from F1 mini-sector timing lines [S28].
  - It uses the same livetiming feed and adds no lateral data (**UNVERIFIED** that it is identical; no evidence of another source).
- **AWS F1 Insights / Track Pulse:** internal to F1 broadcast production. Inputs are timing, sensor data, radio and race control [S18]. Nothing is published as data.
- **FIA documents:** timing PDFs are posted on fia.com, such as the Monaco 2025 "Race Sector Analysis" and "Best Sector Times", branded TAG Heuer [S29].
  - They contain sector and lap times (useful as authoritative anchors and corrections).
  - They contain no positions.
- **F1 TV data/tracker channel:** this is the same gated feed (see 1.6).
- **F1 TV onboard video:** 22 onboards plus replays [S20]. Terms of use forbid copying, recording, downloading, storing and scraping (clause 9.2(c), 9.2(k)), and also tampering with or using timing data (9.2(f)). Use is for personal, non-commercial purposes only (9.2(a)) [S19].
- **formula1.com site terms:** redistributing downloaded material needs prior written permission [S19b].

---

## 5. Position sources independent of the X/Y feed

Accuracy figures marked "Estimate" are my arithmetic and still need validation; see Open questions.

### 5.1 Timing-derived longitudinal position (primary)
- **Independence:** FastF1 `calculate_differential_distance` is literally `self["Speed"] / 3.6 * dt`, and `integrate_distance` is its `cumsum()` [S7]. `calculate_driver_ahead` uses only `session.car_data` [S7]. CarData and Position are separate topics with separate timestamps. FastF1 tags merged samples with Source `'car'` or `'pos'` [S7c].
  - Whether F1 derives the CarData speed channel from wheel speed (ECU) or from GPS is **UNVERIFIED**. It arrives bundled with RPM, gear, throttle and brake, which points to car telemetry.
- **Method:**
  1. Integrate speed at about 4 Hz.
  2. Rescale each segment so that it exactly fits the known distance between timing anchors.
  3. Anchors are the lap line crossing (ms lap times) and sector 1/2 end times (`Sector1SessionTime`, etc.) [S8]. These come from loops timestamped to 0.0001 s [S9]. Segment boundary times can serve as extra anchors in quali/practice, but not in races [S6].
  4. Get each sector line's distance along the lap from the user's own track model, or from the median integrated distance across many laps.
- **Known error sources:**
  - FastF1 itself warns that "integration error will stack up when used for long slices of data" [S7c]. Rescaling per sector removes the drift.
  - Within a sector, error comes from the 240 ms sampling and integer km/h. Estimate: under 1 % of sector length, about 2-10 m mid-sector, and 0 m at anchors. Sample jitter is also a factor: `Date` is preferred over `Time` [S1].
- **Relative check between two battling cars:** in races, `IntervalToPositionAhead` (s) × speed gives the metre gap [S8][S6]. Updates are about every 4 s [S6]. At 80 m/s a 0.1 s rounding equals 8 m (Estimate).
- **Latency:** archive availability (about 30 min, UNVERIFIED [S15]) plus compute. Recording live with a token gives about 0 min [S16].
- **Compute:** about 20 cars × about 1.5 h × 4 Hz ≈ 430 k samples. Numpy needs seconds (Estimate).

### 5.2 Overtake detection (no X/Y)
- Watch for changes in TimingData `Position` per driver [S8], or the OpenF1 `position` endpoint [S6].
- Confirm with the integrated distances crossing each other (5.1), and with RaceControlMessages to drop pit-stop and penalty swaps [S1].
- In practice, position-order changes appear at timing loops. The physical pass happened somewhere before that. The speed-integration crossover gives the location to about ±10 m (Estimate).

### 5.3 Lateral position (synthesised)
- Neither the public feed nor any legitimate source gives lateral position (sections 1 and 4).
- **Rule:** each car follows the user's optimal racing line. When two cars are within about 1 car length (5.6 m; Estimate based on the 2026 car), shift the car being passed by about 1.5-2 m to the opposite side.
- **Side choice:** about 30 s of manual annotation per overtake from the broadcast replay, logged as `{lap, corner, attacker_side}`.
- **Accuracy:** visually plausible only. True lateral error is about 1-3 m (Estimate).

### 5.4 Low-compute extraction from video (optional, legal caveats in section 4)
| Method | What it gives | Accuracy (Estimate) | Laptop cost (Estimate) | Notes |
|---|---|---|---|---|
| Manual marker crossings from an onboard (brake boards, kerbs, DRS line) | Timestamp per landmark per car | 1 frame: at 25 fps and 300 km/h, 83 m/s ÷ 25 ≈ 3.3 m | About 1-2 min per lap per car, by a human | Strongest extra longitudinal anchor. Only for the cars involved in the incident |
| Timing-tower / gap-graphic OCR at 1 fps (Tesseract on fixed crops) | Order and gaps as broadcast | Same as the feed, plus 1 s | Tens of ms per frame on CPU; a 2 h race takes about 1-3 min | Duplicates TimingData, so of little value |
| Hand-tracing the on-screen track map or driver tracker | 2D dot positions | Same map-matched source, so no gain | — | Not useful: same feed |
| Hand-keying side-by-side from replays | Lateral side | Good enough for which side, not metres | About 30 s per overtake | This is the 5.3 annotation |
| Speed readout OCR from an onboard HUD at 5-10 fps | Speed at a higher rate | ±1 km/h | Minutes per lap | Only if 4 Hz CarData proves too coarse |

Video sources must be legally obtained, for example the official F1 YouTube highlights. F1 TV terms forbid recording and scraping [S19].

---

## Recommended pipeline (about 1 hour after session end, single laptop)

1. **T+0 to 30 min: data.** Run the FastF1 live client during the session with an F1 TV Access token [S2][S4]. This gives a usable file at the chequered flag. Alternatively, pull the static archive when it appears (about 30 min, UNVERIFIED [S15]). Topics needed: CarData.z, TimingData, TimingAppData, RaceControlMessages, TrackStatus, and Position.z Z only (elevation).
2. **Longitudinal position (5.1):** per car, integrate speed and rescale between S/F and sector anchors. Resample to 20 Hz with monotone cubic (PCHIP) interpolation of distance vs time. Never interpolate X/Y.
3. **Mapping to the track:** map distance-along-lap onto the user's own SVG/optimal racing line, not the API path. Z comes from the elevation profile.
4. **Overtakes (5.2):** list Position changes, filter pit/penalty swaps, and locate each crossover.
5. **Lateral position (5.3):** racing line plus side-by-side offset rule. The manual side annotation takes about 30 s per overtake. A typical race has 20-60 passes, so 10-30 min of human time. Annotate only the featured incidents.
6. **Render:** use the existing Blender/video stack.

**Expected accuracy (Estimate):**
- Longitudinal: 0 m at anchors, about 2-10 m mid-sector.
- Relative gap between battling cars: about 5-10 m.
- Lateral: synthetic.

**Compute:** minutes of CPU, with no GPU or DL.

---

## Open questions
1. Validate 5.1 accuracy on a session the user knows: compare integrated per-sector lengths across all laps and drivers. The spread gives the speed bias and noise. Also compare against onboard marker crossings for 2-3 laps.
2. Is CarData speed derived from wheel speed or from GPS? Is there a per-car speed bias (1 % = about 50 m per lap before rescaling)? This is UNVERIFIED.
3. Exact archive latency after October 2026, and whether the archive now needs auth for all topics. FastF1 says "most features" [S4].
4. Are mini-sector segment *timestamps* (not only statuses) usable in races? OpenF1 says segments are unavailable in races [S6]. Check raw TimingData from a 2026 race.
5. EA F1 25 UDP motion rate options: the spec page returned 403 [S27].
6. How Formula Addict works: ask the creator or read the channel descriptions.
7. Legal: whether non-commercial creator use of timing data is acceptable under F1 TV terms 9.2(f) and the formula1.com terms [S19][S19b]. Get advice if the channel is monetised.

---

## Sources
- [S1] FastF1 `fastf1/_api.py` (base URL, pages, decoding, rates, units): https://github.com/theOehrly/Fast-F1/blob/master/fastf1/_api.py
- [S2] FastF1 `fastf1/livetiming/client.py` (signalrcore URL, topics, token factory, no_auth): https://github.com/theOehrly/Fast-F1/blob/master/fastf1/livetiming/client.py
- [S3] FastF1 changelog v3.7.0 (28/11/2025): https://docs.fastf1.dev/changelog/v3.7.x.html
- [S4] FastF1 release notes v3.9.0 (24/10/2026) and site banner: https://docs.fastf1.dev/changelog/index.html ; https://docs.fastf1.dev/
- [S5] FastF1 `fastf1/internals/f1account/__init__.py` (Bearer token to livetiming.formula1.com): https://github.com/theOehrly/Fast-F1/blob/master/fastf1/internals/f1account/__init__.py
- [S6] OpenF1 API docs (car_data, location, intervals, laps/segments, position): https://openf1.org/docs/
- [S7] FastF1 `fastf1/core.py` (calculate_differential_distance, integrate_distance, calculate_driver_ahead): https://github.com/theOehrly/Fast-F1/blob/master/fastf1/core.py
- [S7b] FastF1 `fastf1/req.py` (LivetimingAuthAdapter mounted on LIVETIMING_URL): https://github.com/theOehrly/Fast-F1/blob/master/fastf1/req.py
- [S7c] FastF1 telemetry API docs (integration-error warnings, merge_channels Source flag): https://docs.fastf1.dev/api_reference/telemetry.html
- [S8] FastF1 `_api.py` timing_data / `_laps_data_driver` / `_stream_data_driver` (same file as S1)
- [S9] SVG Europe, F1 Start Analysis Insight, quoting F1's timing engineer (25 loops, 0.0001 s, GPS): https://www.svgeurope.org/blog/headlines/formula-1-enhances-live-race-coverage-in-vital-first-few-seconds-with-new-start-analysis-f1-insight/
- [S10] MultiViewer docs, understanding telemetry: https://multiviewer.app/docs/getting-started/understanding-telemetry
- [S11] Red Hat Developers, 2022-04-28: https://developers.redhat.com/articles/2022/04/28/process-formula-1-telemetry-quarkus-and-openshift-streams-apache-kafka
- [S12] ppatierno/formula1-telemetry README: https://github.com/ppatierno/formula1-telemetry
- [S13] OpenF1 `ingestor_livetiming/real_time/recording.py`: https://github.com/br-g/openf1/blob/main/src/openf1/services/ingestor_livetiming/real_time/recording.py
- [S14] OpenF1 home page (tiers, live window): https://openf1.org/
- [S15] TracingInsights data sources (about 30 min refresh; third party): https://www.mintlify.com/TracingInsights/2026/data-sources
- [S16] FastF1 live timing client docs: https://docs.fastf1.dev/livetiming.html
- [S17] undercut-f1 README (feed changes since the 2025 Dutch GP): https://github.com/JustAman62/undercut-f1
- [S18] AWS M&E blog, Track Pulse: https://aws.amazon.com/blogs/media/f1-revs-up-race-day-broadcasts-with-real-time-data-storytelling ; https://aws.amazon.com/sports/f1/
- [S19] F1 TV subscription terms, clause 9: https://www.formula1.com/en/information/f1-tv-subscription-terms.384sQqjslhQ2Rhm1LdKgfD
- [S19b] formula1.com legal notices: https://www.formula1.com/en/information/legal-notices.7egvZU48hzrypubGBNcQKt
- [S20] What is F1 TV Pro: https://formula1.com/en/page/what-is-f1-tv-pro ; pricing listing: https://www.formula1.com/en-us/subscribe-to-f1-tv
- [S21] FORMULA ADDICT on X: https://x.com/Formuladdict/status/1549747885058789376
- [S22] IAmTomShaw/f1-race-replay README: https://github.com/IAmTomShaw/f1-race-replay
- [S23] FraserTarbet/F1Tracer: https://github.com/FraserTarbet/F1Tracer
- [S24] Lego stop-motion F1 (frame-by-frame reshoot of F1 highlights): https://www.inkl.com/news/here-s-how-stop-motion-lego-films-capture-the-chaotic-charm-of-an-f1-weekend
- [S25] f1-23-udp parser docs (world position in metres): https://github.com/MacManley/f1-23-udp
- [S26] F1 2020 telemetry spec mirror (packet rates "as specified in menus", lap distance in metres): https://f1-2020-telemetry.readthedocs.io/en/stable/telemetry-specification.html
- [S27] EA F1 25 UDP specification (403 to automated fetch): https://forums.ea.com/blog/f1-games-game-info-hub-en/f1%C2%AE-25-udp-specification/12187347
- [S28] MultiViewer site and Race Trace docs: https://multiviewer.app/ ; https://multiviewer.app/docs/usage/race-trace
- [S29] FIA timing PDF example (Monaco 2025 race sector analysis): https://www.fia.com/sites/default/files/2025_08_mon_f1_r0_timing_racesectoranalysis_v01.pdf

---

## 6. Reverse-engineering real-time mini-maps with true lateral placement (2026-11-26)

Question: a real-time project (run by someone with an F1 TV subscription) showed a mini-map where every car's dot moved like the real car, apparently including lateral placement (inside/outside, side-by-side). How does it work, and does any feed carry true lateral position?

Method: I read the source of f1-dash, undercut-f1, OpenF1, FastF1, f1viewer, f1-race-replay and Sportradar's public F1 proto files (shallow clones, code read, not run). I also ran **my own measurement on a real LIVE SignalR recording** (6.3). Citations [L#] are listed at the end of this section. **UNVERIFIED** = not confirmed from a primary source. **Estimate** = my own arithmetic.

### 6.0 TL;DR
1. **Every public real-time F1 mini-map uses one feed: `Position.z` on `wss://livetiming.formula1.com/signalrcore`.** This covers MultiViewer, f1-dash, undercut-f1, F1ReplayTiming, f1_sensor and LiveF1. Since the 2025 Dutch GP, F1 sends `Position.z` and `CarData.z` only to connections authenticated with an F1 TV token [L3][L9][L10][L11]. That is why "someone with F1 TV" was needed.
2. **That feed is map-matched in LIVE and in RACES too, not only in the practice archive.** I decoded a real live SignalR capture of the 2024 British GP race (undercut-f1 sample data): 20 drivers, 129,895 samples. The median distance of a car's sample to the polyline of all *other* cars was **0.0 cm, p90 1.6 cm, p99 6 cm** (6.3). The 2024 Miami and Bahrain race archives gave the same result: median 0.0 cm, p90 1.1-1.3 cm. **Evidence strength: strong** for 2024 live and race. For the post-October-2026 authenticated stream it is a strong inference: same topic name, same format, and same clients unchanged apart from auth. A 2026 live capture has not been tested.
3. **So the lateral motion the user saw is almost certainly not in the data.**
   - At mini-map scale, a 2-4 m lateral offset is about 0.2-1 px. **Estimate:** a 5 km circuit drawn about 400 px wide is about 12 m/px. A typical 8-12 px dot is about 100-150 m across.
   - Two cars "side by side" on a snapped path therefore look like two overlapping dots, a few metres apart along the track.
   - What reads as "lateral" comes from:
     - the pit-lane path, which is a separate path in Position.z
     - dots drawn on a map whose outline is not exactly the snapped path, such as an SVG or a different lap
     - stacked or overlapping dot rendering
     - smoothing (undercut-f1 fits a curve over 7 samples [L4])
     - the viewer's impression
   - This is UNVERIFIED for the specific project, because I could not identify it. Ask the user for a link or screenshot.
4. **The only documented feed with richer position is B2B: Sportradar Live Data F1 (gRPC).**
   - Its `CarPositionEvent` carries per-driver `posX/posY/posZ` in centimetres, plus `speed`, `direction`, `attitudeYaw/Pitch/Roll` and `progression` (0-10000 per lap). A per-stage CSV ENU track model goes with it [L12][L13][L14].
   - Access needs a Sportradar SSO token and booked F1 stages. It is commercial, aimed at betting.
   - Whether its x/y is also snapped is **UNVERIFIED**. Its proto says the coordinates are "defined by the track model".
   - Since February 2025, F1's official betting-data supplier is ALT Sports Data, so it is unclear whether Sportradar still has the feed (UNVERIFIED [L15]).
5. **F1 TV's own "Driver Tracker" and "Data Channel" are video streams, not data APIs.** f1viewer's F1 TV client lists them as `AdditionalStreams` titled `TRACKER` and `DATA`, played through `/2.0/R/ENG/<type>/ALL/CONTENT/PLAY` HLS/DASH [L16]. There is no separate F1 TV position-data endpoint in any client I read.

### 6.1 Candidate projects
| Project | Real-time? | Data source and topics | Map geometry | Dot movement and lateral |
|---|---|---|---|---|
| **MultiViewer** (multiviewer.app) | Yes, needs F1 TV | Same livetiming feed: "real-time telemetry from the cars, together with timing data" [S10]. Changelog v1.14.1: "Add request authorization for F1's live timing endpoint"; v2.11.0 (16/10/2026): F1 "started asking for an F1 TV sign-in before it sends replay timing data"; v2.15.1 (6/11/2026): "bursts of late messages ... made the cars on the Track Map stop" [L1] | Its public circuit API `api.multiviewer.app/api/v1/circuits/<circuitKey>/<year>` returns `x`,`y` (916 points for Silverstone), `rotation`, `corners`, `marshalSectors`, and a `candidateLap` (Silverstone: driver 5, 2022 FP1 lap 2). So the outline is one real Position.z lap in the same 1/10 m frame [L2] | Dots on the snapped path. No lateral data. Changelog never mentions lateral, smoothing or side-by-side [L1] |
| **f1-dash** (slowlydev, f1dash.net) | Yes | Rust `realtime/src/f1.rs` subscribes to 17 topics including `CarData.z` and `Position.z` on `livetiming.formula1.com/signalrcore`, with **no auth** (last commit 6/6/2026) [L5] | Fetches the MultiViewer circuit API (`dashboard/src/lib/fetchMap.ts`) [L5] | **The current Map.tsx no longer uses Position.z.** `// const positions = ...` is commented out. `getDriverPosition()` places each dot at `furthest TimingData mini-sector segment / segment count` along the outline, +0.5 segment if in progress, with CSS `transition: all 1s linear` [L5]. Coarse, and on the centreline only |
| **undercut-f1** (JustAman62) | Yes, needs F1 TV | `LiveTimingClient.cs` topics: Heartbeat, ExtrapolatedClock, TimingStats, TimingAppData, WeatherData, TrackStatus, DriverList, RaceControlMessages, SessionInfo, SessionData, LapCount, TimingData, TeamRadio, plus "Only available with subscription": `CarData.z`, `Position.z`, `ChampionshipPrediction`, `PitLaneTimeCollection`; also `PitStopSeries`. Token from the `login-session` cookie (`subscriptionToken`) via `AccessTokenProvider` [L3][L4] | MultiViewer circuit API (`SessionInfoProcessor.cs`) [L4] | Raw Position.z X/Y. Optional `TrackPositionSmoother`: renders 1.5 s behind newest sample, fits 7 points, resyncs after 3 s lag, says the feed's "typical update gap (~1s)" [L4]. No lateral |
| **F1ReplayTiming** PR #127 (23/10/2026) | Yes, opt-in | "F1 only sends `Position.z` and `CarData.z` on the SignalR stream to authenticated connections". `Authorization: Bearer` on negotiate and WebSocket. Token about 4 days, no refresh. "Position/CarData arrived about once a second each" [L9] | - | Cars in pit box hidden, "otherwise they all snap onto the start/finish straight" [L9] |
| **f1_sensor** (Home Assistant) issue #1014, São Paulo 8/11/2026 | Yes, F1 TV token valid | Position.z/CarData.z "arrive in bursts with gaps of 6-37 s" while TimingData is continuous. Map "freezes for 4-6 seconds, then all cars jump" [L10] | - | Shows 2026 live delivery can be very bursty, so a client needs a playback buffer |
| **LiveF1** (GoktugOcal) issue #9 | Yes | Maintainer (16/3/2026): legacy `/signalr` "is not publishing ... CarData.z and Position.z". `/signalrcore` "requires F1TV subscription". Fixed in v1.3.0 (24/10/2026) [L11] | - | - |
| **OpenF1** | Live = paid tier | Ingestor topics: `CarData.z`, `Position.z` (-> `location` x/y/z untouched), `TimingData`, `TimingAppData`, `DriverRaceInfo` (-> intervals, overtakes via `OvertakeState == 2`), `PitLaneTimeCollection`, `PitStop`, `PitStopSeries`, `ChampionshipPrediction`, `RaceControlMessages`, `SessionData`, `SessionInfo`, `TeamRadio`, `WeatherData`, `DriverList`, `Heartbeat` [L6] | - | Own docs: location "lacks details about lateral placement" [S6] |
| **IAmTomShaw f1-race-replay** | **No**: replay from FastF1 archive (`get_race_telemetry`, `lap.get_telemetry()`) [L7] | - | - | Snapped archive X/Y |
| **F1 Live Pulse, fastcarmaps, f1livedata, PITWALL** | Yes | They don't say. fastcarmaps: "using Formula 1 timing data", "Live maps depend on available telemetry". PITWALL labels its circle map as estimated from timing when there is no position data [L17] | - | Unknown. Almost certainly the same feed (UNVERIFIED) |
| **F1 TV Driver Tracker / Data Channel** | Yes (video) | HLS/DASH `AdditionalStreams` titled `TRACKER` / `DATA` [L16] | - | A rendered graphic. Rendering method not public |
| **AWS Track Pulse / F1 Insights** | Broadcast-internal | Timing, sensor, radio and race-control inputs [S18]. Not offered as a data product | - | - |
| **Apple TV (US, 2026)** | Yes (video) | "Driver Tracker for a bird's-eye view of the race" is one of the extra live feeds [L18] | - | Same F1 TV video feed |
| **Formula Addict / TracingInsights** | Post-session | See sections 2 and 4 | - | - |

### 6.2 Full topic list on the live stream
- **Subscribed by clients:**
  - FastF1 live client: Heartbeat, AudioStreams, DriverList, ExtrapolatedClock, RaceControlMessages, SessionInfo, SessionStatus, TeamRadio, TimingAppData, TimingStats, TrackStatus, WeatherData, Position.z, CarData.z, ContentStreams, SessionData, TimingData, TopThree, RcmSeries, LapCount [L8]
  - undercut-f1 adds ChampionshipPrediction, PitLaneTimeCollection and PitStopSeries [L4]. OpenF1 adds DriverRaceInfo and PitStop [L6].
- **Archive Index.json feed names** (MultiViewer's developer, FastF1 issue #248, 2022) [L19]:
  - SessionInfo, ArchiveStatus, TrackStatus, SessionData, ContentStreams, ChampionshipPrediction, AudioStreams, DriverList
  - TimingDataF1, SPFeed, LapSeries, TimingAppData, TimingData, TopThree, TimingStats, ExtrapolatedClock
  - CarData.z, Position.z, SessionStatus, TyreStintSeries, DriverRaceInfo, LapCount, Heartbeat
  - WeatherData, WeatherDataSeries, TeamRadio, TlaRcm, RaceControlMessages, CurrentTyres, DriverScore, PitLaneTimeCollection
  - A third-party list adds OvertakeSeries, PitStopSeries and PitStop [L20].
- **No topic other than Position.z carries coordinates.**
  - No public source documents a `TrackPosition`, `DriverTracker`, `CarPosition` or GPS topic. A "DriverTracker" topic is not known to exist.
  - `SPFeed` content is undocumented (UNVERIFIED; legacy).
  - `DriverRaceInfo` gives position, gap, interval and `OvertakeState` [L6].
  - `TimingData` mini-sector `Segments` carry status codes only [S6][L5].
- **Position.z format:**
  - Base64 of raw-deflate JSON: `zlib.decompress(b64decode(s), -zlib.MAX_WBITS)` [S1].
  - Structure: `{"Position":[{"Timestamp":ISO,"Entries":{"<num>":{"Status":"OnTrack|OffTrack","X":int,"Y":int,"Z":int}}}]}`.
  - X/Y/Z are in 1/10 m from 2020 [L8].
  - Sample spacing is about 220-240 ms. FastF1 says "(usually) 220ms" [L8]. I measured a median of 0.241 s per driver.
  - Live delivery batches samples: a median of 4 samples per message, one message every 1.02 s (my measurement, 2024 British GP live). In 2026 it can burst with 6-37 s gaps [L10].
- **CarData.z:** channels RPM, Speed, nGear, Throttle, Brake, DRS [L8]. It has no position fields.

### 6.3 Evidence: is Position.z snapped in races and live?
- **Test** (`scratchpad/scripts/live_lateral.py` and `lateral_test.py`, numpy/scipy):
  - For each driver, take every moving OnTrack sample.
  - Find the distance to the nearest segment of the polyline built from **all other drivers'** consecutive samples.
  - Real GPS with racing-line variation would give metres. Snapping to one path gives centimetres.

| Data | Kind | Samples | Median | p90 | p99 |
|---|---|---|---|---|---|
| 2024 British GP race | **LIVE SignalR capture** (`undercut-f1/Sample Data/2024_Silverstone_Race/live.txt`) | 129,895 (20 drivers) | 0.0 cm | 1.6 cm | 6 cm |
| 2024 Miami GP race | archive (FastF1 cache) | 90,440 (21 incl. #241 support car) | 0.0 cm | 1.3 cm | 5 cm |
| 2024 Bahrain GP race | archive | 94,641 | 0.0 cm | 1.1 cm | 5 cm |
| 2026 Chinese GP qualifying | archive | 24,801 | 0.0 cm | 0.3 cm | 13 cm |
| (user's earlier result) practice | archive | 73 laps | within 3 cm | | |

- **Conclusion:** live, race, practice and qualifying are all map-matched to one path. The cm residue is the 1/10 m integer quantisation plus path vertices. Cars running side by side in races are still placed on the same line.
- The archive `.jsonStream` files hold the same message payloads that clients record live (FastF1 and undercut-f1 parse both through one code path [L4][L8]). So "live is richer than archive" is ruled out for 2024. For 2026 it is not tested.
- **Physical system:**
  - F1's timing uses about 25 loops plus GPS [S9].
  - Sportradar says its data comes "from sensors and transponders on the F1 race tracks" with 50-300 ms latency [L13][L15].
  - Il Sole 24 Ore reports that the GPS is not yet accurate enough to automate stewarding decisions [L21].
  - No primary source describes F1's map-matching step. Its existence is shown only by the measurement above.
  - A Sony patent (US10788327B2) describes camera-plus-3D-map car localisation [L22]. There is no evidence that F1 uses it.

### 6.4 F1 TV channels and auth
- **Token:**
  1. Log in at account.formula1.com.
  2. Read the `login-session` cookie. Its URL-decoded JSON is `{"data":{"subscriptionToken":"eyJ..."}}`, a JWT verifiable against `https://api.formula1.com/static/jwks.json`.
  3. FastF1 automates this through `f1login.fastf1.dev` and a local callback [L8]. undercut-f1 uses a WebView, and its README gives the manual steps [L3].
  4. Validity is about 4 days (FastF1/F1ReplayTiming) to "usually a week" (undercut-f1) [S4][L3][L9].
- **F1 TV (video) API** (f1viewer, 2022):
  - Base `https://f1tv.formula1.com`
  - Content details `/3.0/R/ENG/<platform>/ALL/CONTENT/VIDEO/<id>/F1_TV_Pro_Annual/14`
  - Playback `/2.0/R/ENG/<streamType>/ALL/CONTENT/PLAY`, with header `ascendontoken: <subscriptionToken>`
  - Its `AdditionalStreams` include `TRACKER` (Driver Tracker) and `DATA` (Data Channel) as video [L16]. These may have changed since; MultiViewer v2.7.2 says "Updated F1 TV API to support new play endpoint" [L1].
- **Terms:** F1 TV terms clause 9.2 forbids scraping and "using" timing data beyond personal use (see section 4 [S19]).

### 6.5 Reproduction recipe (real-time mini-map)
1. **Subscription:** F1 TV Access or higher [S4]. Get the `subscriptionToken` (6.4) and refresh it each weekend.
2. **Negotiate:**
   - Send OPTIONS to `https://livetiming.formula1.com/signalrcore/negotiate` to obtain the AWSALBCORS cookie (FastF1 does this) [L8].
   - Then POST `.../negotiate?negotiateVersion=1` with `Authorization: Bearer <token>`. Keep the cookies.
3. **Connect:**
   - Open `wss://livetiming.formula1.com/signalrcore?id=<connectionToken>` with the same Bearer header.
   - Send the handshake `{"protocol":"json","version":1}` followed by the 0x1E record separator [L5].
   - Invoke `Subscribe` with a topic array [L5][L8]. The completion returns the initial state.
   - Updates then arrive as `feed` invocations `[topic, data, timestamp]` [L5].
   - Off the shelf: FastF1 `python -m fastf1.livetiming save out.txt` records all of this to a file [S16].
4. **Topics:** `Position.z`, `CarData.z`, `TimingData`, `TimingAppData`, `DriverList`, `TrackStatus`, `RaceControlMessages`, `SessionInfo`, `DriverRaceInfo`.
5. **Decode:** `json.loads(zlib.decompress(base64.b64decode(s), -15))`. X/Y/Z / 10 gives metres. `Status=OffTrack` means pit lane or garage. Hide cars parked in the box [L9].
6. **Playback buffer:**
   - Render about 1.5-2 s behind the newest sample timestamp, and interpolate each car between samples (undercut-f1 `TrackPositionSmoother` pattern [L4]).
   - Use a longer delay (5-40 s) if the 2026 bursting persists [L10].
   - Optionally delay further to sync with the TV, as F1 Live Pulse offers up to 120 s [L17].
7. **Map:**
   - Draw the outline from the MultiViewer circuit API (same frame; apply `rotation`) [L2], or from a recorded Position.z lap.
   - To use our own SVG: fit a 2D similarity or affine transform from the API path to the SVG. Then convert each dot to arc length *s* on the API path and re-place it at the same *s* on our line. That keeps our geometry and uses the feed only for along-track progress. Policy note: section 0 forbids using X/Y in the offline pipeline. For a live map, *s* from Position.z is the only real-time position available. The alternative is f1-dash's mini-sector method, which is coarse.
8. **Lateral placement (synthesised, since the feed has none):**
   - Place each car on our optimal racing line at its *s*.
   - When two cars are within about 1 car length (from delta-s or `DriverRaceInfo` interval x speed), offset the trailing or attacking car +/-1.5-2 m to the side of the next corner's inside, or to the side annotated by hand.
   - Use `DriverRaceInfo.OvertakeState` [L6] and Position changes to time the pass.
   - True lateral would need either Sportradar CarPositionEvent (B2B; snapping UNVERIFIED) or video-based extraction (legal caveats, section 4).

### 6.6 Open items
- Identify the exact project the user saw (link or screenshot). Check whether its dots genuinely leave the path when zoomed in. If they do, it is either applying an offset trick or using a non-F1 source such as a game (EA F1 UDP) or Sportradar.
- Record one 2026 live session with an F1 TV token and rerun `live_lateral.py`, to close the 2026 gap.
- Sportradar track-model CSV `LAYER` values and whether `posX/posY` vary laterally (needs a trial account).

### Sources (section 6)
- [L1] MultiViewer changelog: https://multiviewer.app/changelog
- [L2] MultiViewer circuit API (fetched 2026-11-26): https://api.multiviewer.app/api/v1/circuits/2/2024
- [L3] undercut-f1 README (Dutch GP 2025 note, F1 TV login, `login-session` cookie): https://github.com/JustAman62/undercut-f1
- [L4] undercut-f1 source: `UndercutF1.Data/Client/LiveTimingClient.cs`, `UndercutF1.Data/Processors/TrackPositionSmoother.cs`, `UndercutF1.Data/Processors/SessionInfoProcessor.cs`; sample data `Sample Data/2024_Silverstone_Race/live.txt` (commit of 22/10/2026): https://github.com/JustAman62/undercut-f1
- [L5] f1-dash source: `realtime/src/f1.rs`, `signalr/src/lib.rs`, `dashboard/src/components/dashboard/Map.tsx`, `dashboard/src/lib/fetchMap.ts` (commit of 6/6/2026): https://github.com/slowlydev/f1-dash
- [L6] OpenF1 ingestor collections (`location.py`, `overtakes.py`, `intervals.py`, `pit.py`, etc.): https://github.com/br-g/openf1/tree/main/src/openf1/services/ingestor_livetiming/core/processing/collections
- [L7] f1-race-replay `src/f1_data.py`, `main.py`: https://github.com/IAmTomShaw/f1-race-replay
- [L8] FastF1 source: `fastf1/livetiming/client.py` (topics, negotiate, access_token_factory), `fastf1/_api.py` (pages, 1/10 m, 220/240 ms), `fastf1/internals/f1account/browser.py` (login-session -> subscriptionToken, JWKS) (commit of 25/11/2026): https://github.com/theOehrly/Fast-F1
- [L9] F1ReplayTiming PR #127 (23/10/2026): https://github.com/adn8naiagent/F1ReplayTiming/pull/127
- [L10] f1_sensor issue #1014 (São Paulo 8/11/2026): https://github.com/Nicxe/f1_sensor/issues/1014
- [L11] LiveF1 issue #9: https://github.com/GoktugOcal/LiveF1/issues/9
- [L12] Sportradar livedataf1 proto, `proto/events.proto` (`DriverCarPosition`, `CarPositionEvent`): https://github.com/sportradar/livedataf1
- [L13] Sportradar Live Data F1 docs (gRPC host `stream.ld.betradar.com:443`, SSO token, StreamCarPositionEvents, GetTrackModelURLForStage): https://docs.sportradar.com/live-data/introduction/information-per-sport/f1
- [L14] Sportradar F1 event reference (ENU, /100 to metres, swap X/Y): https://docs.sportradar.com/live-data/introduction/information-per-sport/f1/f1-event-reference
- [L15] F1 + ISG + Sportradar in-play betting: https://www.formula1.com/en/latest/article/f1-joins-isg-and-sportradar-to-enable-live-in-play-betting.493nA1bUsUQMEKO60sCmi6 ; ALT Sports Data appointed (2025): https://www.formula1.com/en/latest/article/formula-1-appoints-alt-sports-data-as-official-betting-data-supplier-to.3bmi21rSCWWSSTPkmq3Yij ; Sportradar latency quote: https://igamingbusiness.com/sports-betting/product-technology-sports-betting/driving-the-f1-in-race-betting-experience/
- [L16] f1viewer `pkg/f1tv/v2/api.go` (F1 TV endpoints, TRACKER/DATA streams; last commit 2022): https://github.com/SoMuchForSubtlety/f1viewer
- [L17] F1 Live Pulse: https://www.f1livepulse.com/en/features/real-time/ ; fastcarmaps: https://fastcarmaps.com/ ; PITWALL: https://www.pitwall.info/
- [L18] Apple Newsroom, Las Vegas GP 2026: https://www.apple.com/newsroom/2026/11/formula-1-las-vegas-grand-prix-streams-live-on-apple-tv-this-weekend/
- [L19] FastF1 issue #248 (feed list from Index.json): https://github.com/theOehrly/Fast-F1/issues/248
- [L20] LiveF1 topic list (third-party, descriptions unreliable): http://livef1.goktugocal.com/livetimingf1/data_topics.html
- [L21] Il Sole 24 Ore on AWS/F1 data: https://en.ilsole24ore.com/art/behind-the-scenes-in-f1-a-grand-prix-story-thanks-to-aws-support-AIV0dwpD
- [L22] Sony patent US10788327B2: https://patents.google.com/patent/US10788327B2/en
