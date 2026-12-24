import json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def generate():
    frames=[]
    for i in range(240):
        a=2*math.pi*i/240
        p=[4*math.sin(a),2.6+.35*math.sin(2*a),4*math.cos(a)]
        c=[p[0]+7*math.sin(a+.7),p[1]+3.5,p[2]+7*math.cos(a+.7)]
        yaw=a+.7; pitch=-math.atan2(3.5,7)
        frames.append(dict(t=i/24,object=dict(position=p,angles=[.12*math.sin(a),a+math.pi/2,.18*math.cos(a)]),camera=dict(position=c,angles=[pitch,yaw,0]),light=dict(position=[8*math.cos(a),8,8*math.sin(a)])))
    (ROOT/'trajectory.json').write_text(json.dumps(frames,indent=2),encoding='utf-8')
    return frames
if __name__=='__main__': generate()
