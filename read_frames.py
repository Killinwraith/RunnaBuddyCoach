from typing import Iterator
from models.video_info import VideoInfo
from models.frame import Frame

import cv2

def read_frames(video: VideoInfo, start_s: float = 0.0, end_s: float | None = None) -> Iterator[Frame]:
    # open the capture; raise an error if it didn't open
    # index = 0
    # try:
    #     loop:
    #         grab the next frame; stop if there isn't one
    #         work out time_s
    #         past end_s?       -> stop
    #         at/after start_s? -> retrieve the image, yield a Frame
    #         index += 1
    # finally:
    #     release the capture

    return (0, 0,0)