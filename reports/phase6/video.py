from pathlib import Path
import subprocess as sp, wave, textwrap
r=Path('.venv/review6').resolve()
out=Path('8. Pitch video')
ff=next(Path('.venv/media/imageio_ffmpeg/binaries').glob('*.exe'))
def run(args):sp.run([str(ff),'-loglevel','error','-y',*map(str,args)],check=True)
def stamp(t):
 ms=round(t*1000)
 return f'00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}'
t=0
subs=[]
clips=[]
board=['# DeliverAI pitch recording guide','','The MP4 uses Microsoft Zira synthetic speech over PowerPoint exports and sequential captures from the running local prototype. It is a demonstration draft. Record your own voice and screen for the student submission. Review the wording and confirm rules for AI assistance. No interviews or participants appear.','','Use a 16:9 window. Hide notifications and identifying details. Open the app on port 8502 and rehearse the two orders. Use the script in narration.txt, the slide numbers below and the companion subtitles. The student can pronounce DeliverAI as Deliver A I.','','Start | Action or visual','---|---']
actions=dict(overview='Show default overview',rate='Select Late rate',filter='All dates, RJ, Bed bath table',empty='Open Assess order',entry='SP, Friday, 20',fri='Assess and show flagged score',tue='Switch to Tuesday and assess again',model='Open Model analytics')
for line in (out/'narration.txt').read_text(encoding='utf8').splitlines():
 k,words=line.split('|')
 with wave.open(str(r/(k+'.wav'))) as w:d=w.getnframes()/w.getframerate()+.45
 board.append(stamp(t)[:8]+' | '+actions.get(k,'PowerPoint slide '+k[1:]))
 parts=textwrap.wrap(words,80)
 a=t
 for part in parts:
  b=a+(d-.45)*len(part)/sum(map(len,parts))
  subs.append(f'{len(subs)+1}\n{stamp(a)} --> {stamp(b)}\n'+textwrap.fill(part,42)+'\n')
  a=b
 t+=d
 clips.append("file '"+k+".mp4'")
 run(['-loop','1','-framerate','12','-i',r/(k+'.png'),'-i',r/(k+'.wav'),'-af','apad','-t',d,'-vf','scale=1600:900,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-c:a','aac','-ar','44100',r/(k+'.mp4')])
print('Duration',t)
(r/'clips.txt').write_text('\n'.join(clips))
(out/'Storyboard.md').write_text('\n'.join(board),encoding='utf8')
(out/'DeliverAI.srt').write_text('\n'.join(subs),encoding='utf8')
run(['-f','concat','-safe',0,'-i',r/'clips.txt','-i',out/'DeliverAI.srt','-c','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart',out/'DeliverAI.mp4'])
run(['-i',out/'DeliverAI.mp4','-f','null','-'])

