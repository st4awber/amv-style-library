"""Sample local references. Python 3 + numpy, Pillow, imageio-ffmpeg."""
from pathlib import Path
import argparse, subprocess as sp
import numpy as np
from PIL import Image,ImageDraw,ImageOps
import imageio_ffmpeg as ff

def peaks(x,rate,gap=.45):
    selected=[]
    for i in np.argsort(-x):
        t=float(i)/rate
        if x[i]<=0:break
        if all(abs(t-a)>gap for a in selected):selected.append(t)
        if len(selected)>=5:break
    return [round(t,2) for t in sorted(selected)]

def sample(file,out,start,dur):
    read=ff.read_frames(str(file))
    meta=next(read);read.close()
    w,h=meta['size'];span=min(meta['duration']-start,dur)
    if span<=0:raise ValueError(file)
    cmd=[ff.get_ffmpeg_exe(),'-v','error','-ss',str(start),'-i',str(file),'-t',str(span)]
    fps=min(30,meta['fps'])
    def grab(args):return sp.check_output(cmd+args+['-'])
    data=grab(['-an','-vf',f'fps={fps},scale=128:96','-pix_fmt','rgb24','-f','rawvideo'])
    frames=np.frombuffer(data,np.uint8).reshape(-1,96,128,3)
    diff=np.abs(np.diff(frames[:,::3,::3].astype('f'),axis=0)).mean((1,2,3))
    jumps=peaks(np.r_[0,diff],fps)
    audio=[]
    if meta.get('audio_codec'):
        y=np.frombuffer(grab(['-vn','-ac','1','-ar','8000','-f','f32le']),'<f4')
        rms=np.sqrt((y[:len(y)//160*160].reshape(-1,160)**2).mean(1))
        audio=peaks(np.diff(rms,prepend=0),50)
    width=122 if w>=h else 72;height=round(width*h/w)
    def sheet(times):
        canvas=Image.new('RGB',((width+2)*len(times),height+15))
        draw=ImageDraw.Draw(canvas)
        for i,t in enumerate(times):
            pic=Image.fromarray(frames[min(len(frames)-1,round(t*fps))]).resize((width,height))
            canvas.paste(pic,(i*(width+2),0))
            draw.text((i*(width+2),height),f'{start+t:.2f}',fill='white')
        return canvas
    a=sheet(np.linspace(.04,.96,10)*span)
    b=sheet([max(0,min(span,t)) for c in jumps[:5] for t in (c-.09,c+.08)])
    pic=Image.new('RGB',(a.width,2*a.height));pic.paste(a);pic.paste(b,(0,a.height))
    pic.save(out/(file.stem+'.jpg'),quality=90)
    print(file.stem,w,h,meta['fps'],round(span,2),'visual +s',jumps,'audio +s',audio)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('files',type=Path,nargs='+');p.add_argument('--out',type=Path,required=True)
    p.add_argument('--start',type=float,default=0);p.add_argument('--seconds',type=float,default=90)
    args=p.parse_args();args.out.mkdir(exist_ok=True,parents=True)
    for f in args.files:sample(f,args.out,args.start,args.seconds)
