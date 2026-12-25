from pathlib import Path
import av
import cv2


def compare_timestamps(video_path, log_file):
  name = Path(video_path).name
  log_file.write(f"Video Path: {video_path}\n")

  # 1. OpenCV Setup
  cap = cv2.VideoCapture(video_path)
  cv_fps = cap.get(cv2.CAP_PROP_FPS)

  # 2. PyAV Setup (multi-threaded)
  container = av.open(video_path)
  stream = container.streams.video[0]
  stream.cctx.thread_type = "AUTO"
  time_base = float(stream.time_base)
  av_frames = container.decode(video=0)

  log_file.write(
      f"Detected OpenCV FPS: {cv_fps:.4f} | PyAV Timebase: {time_base}\n"
  )
  log_file.write("-" * 75 + "\n")
  log_file.write(
      f"{'Frame':<6} | {'OpenCV POS_MSEC':<16} | {'PyAV PTS (sec)':<16} |"
      f" {'Drift (ms)':<12}\n"
  )
  log_file.write("-" * 75 + "\n")

  frame_idx = 0
  max_drift = 0.0

  while True:
    # grab() reads metadata/timestamps without decoding full image pixels
    if not cap.grab():
      break
    cv_ms = cap.get(cv2.CAP_PROP_POS_MSEC)

    try:
      av_frame = next(av_frames)
      av_sec = av_frame.pts * time_base
      av_ms = av_sec * 1000.0
    except StopIteration:
      break

    drift = abs(cv_ms - av_ms)
    if drift > max_drift:
      max_drift = drift

    log_file.write(
        f"{frame_idx:<6} | {cv_ms:<16.3f} | {av_sec:<16.6f} | {drift:<12.3f}\n"
    )
    frame_idx += 1

    if frame_idx % 500 == 0:
      print(f"\r{name}: processed {frame_idx} frames...", end="", flush=True)

  cap.release()
  container.close()
  summary = (
      f"Finished reading {frame_idx} total frames | Max Drift:"
      f" {max_drift:.3f} ms\n\n"
  )
  log_file.write(summary)
  print(f"\r{name}: {summary.strip()}")


if __name__ == "__main__":
  log_path = Path(__file__).parent / "timestamp_comparison.log"

  videos = [
      (
          "/Users/hetangmehta/Desktop/Hetang"
          " Mehta/RunningAnalysisTool/RunnaBuddyCoach/Samples/IMG_2141 (1).MOV"
      ),
      (
          "/Users/hetangmehta/Desktop/Hetang"
          " Mehta/RunningAnalysisTool/RunnaBuddyCoach/Samples/IMG_2146 (1).MOV"
      ),
  ]

  with open(log_path, "w", encoding="utf-8") as log_file:
    for video in videos:
      compare_timestamps(video, log_file)

  print(f"Full log saved to: {log_path}")
