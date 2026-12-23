# hoja.py <out.png> <filter|-> <image>...: all images side by side in one sheet (7 per row, cells 274×390),
# each through an optional ffmpeg filter chain first. Notan: "format=gray,gblur=sigma=2.5,lut=y='if(gt(val,110),255,0)'"
import subprocess, sys
out, flt, imgs = sys.argv[1], sys.argv[2], sys.argv[3:]
W, Hh, per = 274, 390, 7
ins = []; fc = ""; lay = []
for i, p in enumerate(imgs):
    ins += ["-i", p]; f = "" if flt == "-" else "," + flt
    fc += f"[{i}]scale={W}:{Hh}:flags=area{f},format=rgb24[n{i}];"; lay.append(f"{(i % per) * W}_{(i // per) * Hh}")
fc += "".join(f"[n{i}]" for i in range(len(imgs))) + f"xstack=inputs={len(imgs)}:layout={'|'.join(lay)}:fill=gray"
subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *ins, "-filter_complex", fc, out], check=True)
