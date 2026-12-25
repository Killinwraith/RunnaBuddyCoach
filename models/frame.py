import numpy as np
from dataclasses import dataclass

@dataclass(frozen=True, slots=True, eq=False)
class Frame:
    index:int # Position in the original video, not in the trimmed section
    time_s:float   # Seconds from the start of the original video
    image:np.ndarray    # BGR image, height × width × 3, uint8