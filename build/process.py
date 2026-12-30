import subprocess, json, os, sys
from PIL import Image
R='/home/claude/studio/raw'; O='/home/claude/studio/out'; WM='/home/claude/studio/build/wm.png'
items = {
 # slug: (source, poster_time)
 'sama-opening': (f'{R}/ig/DaTRGuRs4FH.mp4', 2.0),
 'prizero-surface': (f'{R}/ig/DaDuBGWoBVG.mp4', 4.0),
 'dd-china': (f'{R}/ig/DhC-CT-IIwd.mp4', 3.0),
 'prizero-latitude': (f'{R}/ig/DZiG_W7kt3c.mp4', 1.0),
 'euro-brands': (f'{R}/euro-brands.mp4', 4.5),
 'hefny-mix': (f'{R}/final-hefny.mp4', 3.0),
 'one-day': (f'{R}/one-day.mp4', 1.5),
 'moez': (f'{R}/mo3ez-vol1.mov', 12.0),
 'freshii': (f'{R}/freshii.mp4', 1.0),
 'davinci': (f'{R}/davinci.mov', 4.0),
 'dd-wholesale': (f'{R}/ig/DbS_3m6MM4b.mp4', 2.0),
}
only = sys.argv[1:] or list(items)
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit(1)
VF="scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1"
for slug in only:
    src,pt=items[slug]
    full=f'{O}/{slug}.mp4'; prev=f'{O}/{slug}-p.mp4'; post=f'{O}/{slug}.webp'
    if 'full' in os.environ.get('STEPS','full,prev,post'):
        run(['ffmpeg','-v','error','-y','-i',src,'-i',WM,'-filter_complex',
             f"[0:v]{VF},fps=30[v];[1:v]scale=150:-1,format=rgba,colorchannelmixer=aa=0.8[w];[v][w]overlay=W-w-20:20[o]",
             '-map','[o]','-map','0:a?','-c:v','libx264','-preset','veryfast','-crf','26','-profile:v','high','-pix_fmt','yuv420p',
             '-c:a','aac','-b:a','96k','-ac','2','-movflags','+faststart',full])
    if 'prev' in os.environ.get('STEPS','full,prev,post'):
        run(['ffmpeg','-v','error','-y','-ss','0','-t','6','-i',full,'-an','-vf','scale=360:640,fps=24',
             '-c:v','libx264','-preset','veryfast','-crf','31','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart',prev])
    if 'post' in os.environ.get('STEPS','full,prev,post'):
        run(['ffmpeg','-v','error','-y','-ss',str(pt),'-i',full,'-frames:v','1','-vf','scale=540:960','/tmp/_p.png'])
        Image.open('/tmp/_p.png').convert('RGB').save(post,'WEBP',quality=78,method=6)
    sz=lambda f: os.path.getsize(f)//1024 if os.path.exists(f) else 0
    print(f'{slug:18} full {sz(full)}KB  prev {sz(prev)}KB  poster {sz(post)}KB', flush=True)
