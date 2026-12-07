# comparar_traza.py <recording.mp4> <frames dir> <collage|caja> <frame> [<frame> ...]: our rendered frames against the recording, on the strips where the
# recording shows its background and ours shows ours (no tile, cover or text on either). Both are brought to 402 x 715 (the stage's window on the
# recording: recording px times 1080/402, the collage moved up 70 px) and smoothed 5 x 5 against the grain. Prints the mean colour difference of 255.
# collage: ours at 16 s is the recording at 16.787 s; strips rows 205-223 and 558-595 of 874. caja: ours at 21 s is 35.1 s; side strips (x < 56, x > 354;
# rows 130-540) and the band above the covers (rows 132-192).
import sys,subprocess,numpy as np
REC,DIR,WHICH=sys.argv[1:4]; T0,R0,OFF=(16.0,16.787,70) if WHICH=='collage' else (21.0,35.1,0); top=((OFF-960)/2349+.5)*874
def raw(args): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-nostdin']+args+['-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(715,402,3).astype(float)
def bl(a): P=np.pad(a,((2,2),(2,2),(0,0)),mode='edge'); return sum(P[i:i+715,j:j+402] for i in range(5) for j in range(5))/25
Y,X=np.mgrid[0:715,0:402]; Yr=Y+top
M=((Yr>=205)&(Yr<=223))|((Yr>=558)&(Yr<=595)) if WHICH=='collage' else (((X<56)|(X>354))&(Yr>=130)&(Yr<540))|((Yr>=132)&(Yr<192))
for f in map(int,sys.argv[4:]):
    t=f/30-T0+R0; o=bl(raw(['-i','%s/%06d.png'%(DIR,f),'-vf','scale=402:715:flags=area'])); r=bl(raw(['-ss','%.3f'%t,'-i',REC,'-vf','crop=1206:2143:0:%d,scale=402:715:flags=area'%round(3*top)]))
    print('frame %d (ours %.2f s, recording %.2f s): %.1f of 255 on %d px; against bare ground %.1f'%(f,f/30,t,np.abs(o-r)[M].mean(),M.sum(),np.abs(r-28)[M].mean()))
