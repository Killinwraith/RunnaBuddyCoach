# one per video, returned by a separate get_video_info(path)
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True, slots=True, eq=False)
class VideoInfo:

    path:Path                     # Source file
    width:int                   # Size of the upright image
    height:int                 # Size of the upright image
    reported_fps:float     # What the file claims, for display only
