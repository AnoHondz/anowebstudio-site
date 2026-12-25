"""Render a small, silent workflow comparison from the portfolio's existing
licensed Pexels source, actual Film Room tracking output, and reframe output.
No music, new footage, AI inference or synthetic player movement.
"""
from pathlib import Path
import argparse, subprocess, os
root=Path(__file__).resolve().parent.parent
media=root/"portfolio-site/assets/media"
ap=argparse.ArgumentParser()
ap.add_argument("--ffmpeg",default="ffmpeg")
ap.add_argument("--font",default=("C:/Windows/Fonts/segoeuib.ttf" if os.name=="nt" else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
args=ap.parse_args()
font=str(Path(args.font)).replace("\\","/").replace(":","\\:")
def stage(i,title,sub,vertical=False):
 scale="scale=-2:486" if vertical else "scale=864:486"
 return f"[{i}:v]fps=24,{scale},pad=960:540:(ow-iw)/2:0:color=0x0b1428,setsar=1,format=yuv420p,setpts=PTS-STARTPTS,drawbox=x=0:y=486:w=960:h=54:color=0x101d37:t=fill,drawtext=fontfile='{font}':text='{title}':fontcolor=white:fontsize=18:x=17:y=495,drawtext=fontfile='{font}':text='{sub}':fontcolor=0xbbcfff:fontsize=12:x=17:y=519,fade=t=in:st=0:d=0.18:color=0x0b1428,fade=t=out:st=2.82:d=0.18:color=0x0b1428[v{i}]"
filters=";".join([stage(0,"01 / ORIGINAL INPUT","Same licensed Pexels sample - source frame"),stage(1,"02 / FILM ROOM","Actual player and ball detection output"),stage(2,"03 / CONTENT STUDIO","Actual vertical reframe output",True),"[v0][v1][v2]concat=n=3:v=1:a=0[vout]"])
out=media/"signature-workflow-preview.mp4"
cmd=[args.ffmpeg,"-hide_banner","-loglevel","error","-y"]
for f in ("fr-raw.mp4","fr-cv.mp4","fr-reframe.mp4"):cmd+=["-ss","3","-t","3","-i",str(media/f)]
cmd+=["-filter_complex_threads","1","-filter_complex",filters,"-map","[vout]","-an","-c:v","libx264","-preset","medium","-crf","27","-pix_fmt","yuv420p","-movflags","+faststart",str(out)]
subprocess.run(cmd,check=True)
subprocess.run([args.ffmpeg,"-hide_banner","-v","error","-i",str(out),"-f","null",os.devnull],check=True)
print(out.name,out.stat().st_size)
