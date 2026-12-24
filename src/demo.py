import json, math, time
import numpy as np
from generate import ROOT
W,H=640,400

def load(name):
    v=[]; f=[]
    for line in (ROOT/'assets'/name).read_text().splitlines():
        p=line.split()
        if not p: continue
        if p[0]=='v': v.append(list(map(float,p[1:4])))
        elif p[0]=='f':
            ids=[int(x.split('/')[0])-1 for x in p[1:]]
            f.extend((ids[0],ids[i],ids[i+1]) for i in range(1,len(ids)-1))
    verts=np.array(v)
    if name == 'shuttle.obj' and len(verts)==310:
        verts=verts[:,[1,2,0]] * np.array([1,1,-1])
        verts=(verts-(verts.max(axis=0)+verts.min(axis=0))/2)* (3.75/np.ptp(verts[:,2]))
    return verts,np.array(f)

def rotation(angles):
    a,b,c=angles; s=math.sin; q=math.cos
    return np.array([[q(c),-s(c),0],[s(c),q(c),0],[0,0,1]])@np.array([[q(b),0,s(b)],[0,1,0],[-s(b),0,q(b)]])@np.array([[1,0,0],[0,q(a),-s(a)],[0,s(a),q(a)]])

def clip(poly,near=.2):
    out=[]
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        ai=a[2]>=near; bi=b[2]>=near
        if ai: out.append(a)
        if ai!=bi: out.append(a+(b-a)*(near-a[2])/(b[2]-a[2]))
    return out

def triangle(img,depth,p,color):
    xy=p[:,:2]; x0=max(0,int(np.floor(xy[:,0].min()))); x1=min(W-1,int(np.ceil(xy[:,0].max()))); y0=max(0,int(np.floor(xy[:,1].min()))); y1=min(H-1,int(np.ceil(xy[:,1].max())))
    if x0>x1 or y0>y1:return
    a,b,c=xy; den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-8:return
    y,x=np.ogrid[y0:y1+1,x0:x1+1]; x=x+.5;y=y+.5
    u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den; v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den; w=1-u-v
    inv=u/p[0,2]+v/p[1,2]+w/p[2,2]; d=depth[y0:y1+1,x0:x1+1]; mask=(u>=0)&(v>=0)&(w>=0)&(inv>d)
    d[mask]=inv[mask]; img[y0:y1+1,x0:x1+1][mask]=color

def render(frame,meshes):
    img=np.empty((H,W,3),np.uint8); img[:]=(37,22,29); depth=np.zeros((H,W))
    cam=frame['camera']; R=rotation(cam['angles']); light=np.array(frame['light']['position'])
    for k,(verts,faces) in enumerate(meshes):
        world=verts if k==0 else verts@rotation(frame['object']['angles']).T+frame['object']['position']
        view=(world-cam['position'])@R; view[:,2]*=-1
        for i,face in enumerate(faces):
            pts=world[face]; n=np.cross(pts[1]-pts[0],pts[2]-pts[0]); ray=light-pts.mean(axis=0); norm=np.linalg.norm(n)*np.linalg.norm(ray)
            if norm<1e-9:continue
            shade=.32+.68*abs(n@ray/norm)
            base=(170+((i*17)%25),77,43) if k==0 else ((225,230,238) if i%5 else (75,100,130))
            color=np.array(base)*shade
            poly=clip(view[face]);
            if len(poly)<3:continue
            p=np.array(poly); p[:,0]=W/2+420*p[:,0]/p[:,2];p[:,1]=H/2-420*p[:,1]/p[:,2]
            for j in range(1,len(p)-1):triangle(img,depth,p[[0,j,j+1]],color)
    return img

def main():
    import pygame
    frames=json.loads((ROOT/'trajectory.json').read_text()); meshes=[load('mars.obj'),load('shuttle.obj')]
    pygame.init(); screen=pygame.display.set_mode((W,H)); pygame.display.set_caption('RK2 - Shuttle over Mars'); font=pygame.font.Font(None,22); clock=pygame.time.Clock(); start=time.monotonic(); running=True
    while running:
        for e in pygame.event.get():
            if e.type==pygame.QUIT or (e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE):running=False
        f=frames[int((time.monotonic()-start)*24)%len(frames)]; img=render(f,meshes)
        pygame.surfarray.blit_array(screen,img.swapaxes(0,1));screen.blit(font.render(f"Time: {f['t']:.2f} s | ESC: exit",True,(255,255,255)),(10,10));pygame.display.flip();clock.tick(24)
    pygame.quit()
if __name__=='__main__':main()
