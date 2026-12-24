# Lays the titles over the rendered poses and builds the film: python finish.py <frames dir> <sound.wav> <out name> [fps of poses, default 12]
# Writes <out>.mp4 (with sound) and <out>-silent.mp4. Titles move on every 24 fps frame; the clay holds each pose.
import sys, os, subprocess; from multiprocessing import Pool; from PIL import Image; import titles as TT
D, SND, OUT = sys.argv[1:4]; P = int(sys.argv[4]) if len(sys.argv) > 4 else 12; N = 36 * 24; LAST = 101 * P // 3   # the end card is locked from 33.6 s, so one pose covers the rest
def fr(i):
    t = i / 24; src = os.path.join(D, f'{min(i * P // 24, LAST) / P:06.3f}.png'); return TT.draw(Image.open(src), t).tobytes()
if __name__ == '__main__':
    miss = [i for i in range(LAST + 1) if not os.path.exists(os.path.join(D, f'{i / P:06.3f}.png'))]
    if miss: sys.exit(f'{len(miss)} poses missing, first at {miss[0] / P:.3f}s')
    w, h = Image.open(os.path.join(D, '00.000.png')).size
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-vf', 'noise=alls=3:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', OUT + '-silent.mp4'], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(fr, range(N), 4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + '-silent.mp4', '-i', SND, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', '36', '-movflags', '+faststart', OUT + '.mp4'], check=True)
