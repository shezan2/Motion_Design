# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Braucht: ffmpeg, plan/beats.json, remotion/public/vo_master.wav, eine EIGENE lizenzierte Musikdatei (Pfade src in Variante a/b ersetzen; die Originale sind kommerzielle Tracks ohne Lizenz und nicht enthalten). Takt-Laenge bar und Offsets sind trackspezifisch.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""Musikbett, zwei Varianten zum Vergleich (Runde 19: "die Musik passt an manchen Stellen nicht ganz, wirkt manchmal komisch").
A  Steve Lacy – Dark Red (Instrumental), durchgehender Abschnitt ohne die Stille im Track, ein Takt faellt auf den Voxel-Raum.
B  Tyler, The Creator – THANK YOU (Instrumental): ab dem ersten Takt des Tracks (sauberer Anfang), ruhiges Intro unter dem Hook.
Beide: -24 LUFS (loudnorm schneidet bis zu 3 s vom Ende ab, deshalb 5 s mehr lesen und danach auf die Reel-Laenge kuerzen). Die Stimme senkt die Musik weich ab (langsame Sidechain statt Pumpen), am Ende 1,8 s Ausblende.
Usage: python3 tools/music.py [a|b]  → assets/music_track_<v>.wav, verlinkt als remotion/public/music_track.wav"""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
import json, subprocess, sys
v = (sys.argv[1] if len(sys.argv) > 1 else 'a').lower()
beats = json.load(open('plan/beats.json'))
total = beats['total']
skill = [b['g'] for b in beats['words'] if b['w'] == 'skill'][4]
if v == 'a':
    # Runde 20: die Stille im Track wirkte wie ein Abbruch. Jetzt ein durchgehender Abschnitt (102–154 s, ohne Pause/Einbruch),
    # so gelegt, dass ein Takt genau auf den Voxel-Raum faellt (g = SKILL + 2); das ruhigere Outro beginnt auf der Endkarte.
    src, bar = 'assets/music/dark_red_instrumental.mp3', 4 * 0.6977
    t = (skill + 2) / 60
    k = int(-(-(101.0 + t - 0.116) // bar))  # Einbruch im Track bei ~100 s vermeiden
    off = 0.116 + k * bar - t
else:
    src, off = 'assets/music/thank_you_instrumental.mp3', 0.023
fo = 1.8
out = f'assets/music_track_{v}.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{off:.3f}', '-t', f'{total + 5:.3f}', '-i', src, '-i', 'remotion/public/vo_master.wav', '-filter_complex',
                f'[0:a]aresample=48000,loudnorm=I=-24:TP=-3:LRA=11,aresample=48000,atrim=0:{total:.3f},asetpts=N/SR/TB,afade=t=in:d=0.25,afade=t=out:st={total - fo:.3f}:d={fo}[m];'
                f'[1:a]aresample=48000,lowpass=f=3000,volume=2[sc];'
                f'[m][sc]sidechaincompress=threshold=0.04:ratio=2.2:attack=180:release=1200:knee=6:makeup=1[out]',
                '-map', '[out]', '-ac', '2', '-c:a', 'pcm_s16le', out], check=True)
subprocess.run(['ln', '-f', out, 'remotion/public/music_track.wav'], check=True)
print(v, f'Track ab {off:.2f} s →', out)
