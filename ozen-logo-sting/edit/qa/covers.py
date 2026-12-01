"""Cover stills (JPEG) from the last frame of each delivered video (the resolved logo on the brand gradient).
usage: python3 covers.py <in_dir> <out_dir> v1"""
import subprocess, sys, os
src, out, ver = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
for fmt in ('9x16', '16x9', '1x1'):
    mp4 = os.path.join(src, f'ozen-logo-sting-{fmt}-{ver}' + '.' + 'mp4')
    jpg = os.path.join(out, f'ozen-logo-sting-{fmt}-{ver}-cover' + '.' + 'jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.05', '-i', mp4, '-frames:v', '1', '-q:v', '2', jpg], check=True)
    print('cover', jpg)
