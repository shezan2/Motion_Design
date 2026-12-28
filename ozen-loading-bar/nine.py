"""9-second cut of the 12-second film: python nine.py IN.mp4 SOUND.wav OUT.mp4   (sound: CUT=9 python sound.py MOTION.npz SOUND.wav)
The quiet stretches run at double speed (every second frame); the hits, the last percent and the logo landing keep their own speed, so nothing stutters."""
import sys, subprocess, numpy as np
FAST = ((17, 27), (44, 66), (66, 110), (111, 135), (152, 172), (186, 194), (205, 213), (264, 298), (344, 354))
KEEP = np.array([f for f in range(360) if not any(a <= f < b and (f - a) % 2 for a, b in FAST)])
def m(f): return np.interp(f, np.append(KEEP, 360), np.arange(len(KEEP) + 1))       # old frame -> new frame
if __name__ == '__main__':
    print(len(KEEP), 'frames'); assert len(KEEP) == 270; drop = '+'.join(f'between(n,{a},{b - 1})*mod(n-{a},2)' for a, b in FAST)
    sys.exit(subprocess.call(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-i', sys.argv[2], '-vf', f"select='not({drop})',setpts=N/30/TB", '-r', '30', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '13', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', '9', '-movflags', '+faststart', sys.argv[3]]))
