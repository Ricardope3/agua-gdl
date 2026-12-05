"""pasos.py <mp4...>: where in a loop the big frame-to-frame steps are (a beat shows as a step every so many frames, the loop's end included)."""
import subprocess, sys, os
import numpy as np
W, H = 270, 480
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32); n = len(fr)
    col = (np.abs(fr - 26.).max(3) > 30).any(0)
    d = np.array([np.abs(fr[(i + 1) % n] - fr[i])[col].mean() for i in range(n)])   # d[n-1] is the step from the last frame back to the first
    med = np.median(d); g = [i for i in range(n) if d[i] > 1.8 * med]
    print(f"{os.path.basename(f)[:-4]:20s} median {med:5.2f}; steps over 1.8 x median start at frames: {' '.join(f'{i}({d[i]:.1f})' for i in g) or 'none'}")
