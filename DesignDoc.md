# RunnaBuddyCoach v0: Design

Status: draft for T2. Decisions below are Hetang's, from the 2026-12-15/16 design sessions. Items marked **TODO** are still open and must be decided by Hetang before T2 is Built.

## Stack

| Part | Choice | Why | Rejected |
| --- | --- | --- | --- |
| Web app | Ruby on Rails (server-rendered views + Hotwire / Turbo Streams) | I want to learn Rails | **Flask**: one language and simpler setup, but doesn't meet my learning goal. **React TS**: not the tech I want to learn now |
| Player + overlay | HTML `<video>` + `<canvas>` in the browser, drawn from joint data | Overlay can be toggled and scales with the player | **Overlay burned into a video copy by OpenCV**: no toggle, needs a re-encode that can break frame timing |
| Analysis | Python script run by Rails as a subprocess (`Open3`) | Python is the best fit for ML and video; subprocess needs no second service or network hop | **FastAPI service on another port**: extra service and HTTP glue for one user on one laptop |
| Pose model (v0) | MediaPipe (33 landmarks, incl. heel and toe), pretrained | No training needed for v0. **TODO:** confirm against T6 comparison | Final choice is made in T6 |
| Video decode | OpenCV or PyAV, **TODO** | Must give real per-frame timestamps (see Timing) | — |
| Storage | JSON files on local disk | Structured, lightweight, fine for one user | **Plain text**: no structure, hard to query. **MongoDB**: a database I don't need until analyses are shared across machines |

**TODO:** Rails background-job queue backend, and why.

**Known cost of subprocess:** the pose model is loaded again on every analysis run.

## Architecture

Solid boxes are decided. Dashed boxes are open decisions (**TODO**).

```mermaid
flowchart LR
    subgraph Browser
        UI["Rails pages<br/>(upload, view, scale marks)"]
        PL["Player<br/>&lt;video&gt; + &lt;canvas&gt; overlay"]
    end

    subgraph Rails["Rails app"]
        CTRL["Controllers"]
        JOB["Background job"]
        Q["Queue backend<br/>TODO"]
    end

    subgraph Python["Python (subprocess)"]
        POSE["Pose detection<br/>decoder TODO + MediaPipe"]
        LATER["T8–T12 stages<br/>smoothing, step events, metrics<br/>TODO: same script or separate runs?"]
    end

    subgraph Disk["Local disk"]
        CLIP[("Original clip<br/>at the user's path")]
        DATA[("analysisData/<br/>one JSON per analysis")]
    end

    UI -- "clip path, view, scale marks" --> CTRL
    CTRL -- "enqueue (path)" --> Q
    Q --> JOB
    JOB -- "runs via Open3, args TODO" --> POSE
    CLIP -- "frames + per-frame timestamps" --> POSE
    POSE -- "JSON progress lines (stdout)<br/>stage, frames done / total" --> JOB
    JOB -- "Turbo Stream progress<br/>rate TODO" --> UI
    POSE -- "joint positions + confidence per frame" --> DATA
    DATA -. "raw joints" .-> LATER
    LATER -. "cleaned tracks, events, metrics<br/>where stored? TODO" .-> DATA
    CLIP -- "video stream" --> PL
    DATA -- "joints + metrics" --> PL

    classDef todo stroke-dasharray: 5 5
    class Q,LATER todo
```

Flow as decided so far:

1. User selects a clip in the Rails app; Rails records its file path.
2. Rails enqueues a background job with the path.
3. The job runs the Python script as a subprocess.
4. The script streams JSON progress lines back; the job pushes them to the page through Turbo Streams.
5. The script writes its results to `analysisData/`.
6. The results page loads the data file and draws the skeleton on a `<canvas>` over the `<video>`.

## Stages

Each stage needs: input → output → where it is stored.

| Stage | Input | Output | Stored in |
| --- | --- | --- | --- |
| Pose detection (T7) | Clip + per-frame timestamps | Joint positions and confidences per frame | `analysisData/` JSON |
| Smoothing / gap filling (T8) | **TODO** | **TODO** | **TODO** (raw must be kept alongside cleaned) |
| Step events (T9) | **TODO** | **TODO** | **TODO** |
| Metrics (T10–T12) | **TODO** | **TODO** | **TODO** |
| Results screen (T14–T15) | **TODO** | — | — |

Pose detection outputs joint *positions*, not angles. Angles are computed in T11.

## Progress

- Each stage reports its name as a subtitle.
- Pose detection also reports frames done / total frames.
- **TODO:** how often progress lines are sent (not one Turbo Stream per frame for 26k frames).

## Rails ↔ Python contract

**TODO:** define exactly:

- command-line arguments in
- progress line format (JSON fields)
- output file path and format
- how failure is signalled (exit code? error line?) and what the page shows
- which stream carries JSON progress and where other output (MediaPipe / library logs) goes, given `popen2e` merges stdout and stderr

## Data format

- One JSON file per analysis in `analysisData/`.
- Name: `VideoFileName_recordingDate_AnalysisDateTime.json`.
- Holds: clip details, recording date, analysis date, and pose data.
- **TODO:** list the exact fields: per-frame index and timestamp, per-joint x / y / confidence, coordinate system, model name and version, settings.
- **TODO:** the joint format the rest of the pipeline uses, independent of which model produced it (the model-swap interface).

## Timing

Frame time comes from each frame's own timestamp, never from a single fps number.

```
for each frame decoded from the file, in order:
    t = that frame's own timestamp (PTS × time_base), in seconds
    store (frame_index, t) alongside the joints
later: any duration = t[b] - t[a], never (b - a) / fps
```

**TODO:** explain in your own words why one fps number is wrong for these clips, using the side clip's numbers.

**TODO:** compare OpenCV (`CAP_PROP_POS_MSEC`) and PyAV (`frame.pts`, `frame.time`) on the side clip and record which gives the real timestamps.

## Assumptions

- Single user (me), running locally on my MacBook.
- The clip stays at the path I gave; I will not move or rename it after analysis.

## Open risks

- Browser overlay: joint coordinates vs what the player shows. The file is stored 1920×1080 but plays portrait (rotation metadata). **TODO:** test early.
- Test clips (T1 on hold): side clip shot on the 0.5x lens, and both clips deliver ~150 fps instead of 240.

## Later (not v0)

- LLM coach that reads the metrics (out of scope for v0).
- Training my own model with RTMPose / RTMW (MMPose) or YOLO pose, using MediaPipe labels that I confirm. **TODO:** check whether YOLO pose has heel and toe points, and what a new model learns from MediaPipe's mistakes.
- Cloud storage (S3 / R2) and hosted models when there are many users.
- Go service for video ingestion, ffmpeg workers, real-time streaming.
