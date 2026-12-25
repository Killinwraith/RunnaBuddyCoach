import av
import cv2

def compare_timestamps(video_path, max_frames=15):
  print(f"Video Path: {video_path}")

  # 1. OpenCV Setup
  cap = cv2.VideoCapture(video_path)
  cv_fps = cap.get(cv2.CAP_PROP_FPS)

  # 2. PyAV Setup
  container = av.open(video_path)
  stream = container.streams.video[0]
  time_base = float(stream.time_base)
  av_frames = container.decode(video=0)

  print(f"Detected OpenCV FPS: {cv_fps:.4f} | PyAV Timebase: {time_base}")
  print("-" * 75)
  print(
      f"{'Frame':<6} | {'OpenCV POS_MSEC':<16} | {'PyAV PTS (sec)':<16} |"
      f" {'Drift (ms)':<12}"
  )
  print("-" * 75)

  for i in range(max_frames):
    # Read OpenCV frame
    ret, _ = cap.read()
    if not ret:
      break
    cv_ms = cap.get(cv2.CAP_PROP_POS_MSEC)

    # Read PyAV frame
    try:
      av_frame = next(av_frames)
      av_sec = av_frame.pts * time_base
      av_ms = av_sec * 1000.0
    except StopIteration:
      break

    drift = abs(cv_ms - av_ms)
    print(f"{i:<6} | {cv_ms:<16.3f} | {av_sec:<16.6f} | {drift:<12.3f}")

  cap.release()
  container.close()


if __name__ == "__main__":
  compare_timestamps("/Users/hetangmehta/Desktop/Hetang Mehta/RunningAnalysisTool/RunnaBuddyCoach/Samples/IMG_2141 (1).MOV")
  compare_timestamps("/Users/hetangmehta/Desktop/Hetang Mehta/RunningAnalysisTool/RunnaBuddyCoach/Samples/IMG_2146 (1).MOV")