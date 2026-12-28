"""WHERE EVERYTHING SITS. All points that parts share, in one place, so that what moves meets what stands. Game coordinates, metres.
   Body frame: ground at y=0 at rest. Axle frame: middle of the axle, z across, not turned at rest. Wheel frame: the wheel's own centre."""
import math,numpy as np
XF,XR,Y0,HZ=1.53,-1.36,.457,.87                # wheel centres
UP,DOWN=.14,.18;LOCK=.60                       # how far a wheel may go up and down from rest (up: the bump stops touch, 2 cm of air are left under the body's flares); the furthest the front wheels steer, radians
V=lambda *a:np.array(a,float)
mz=lambda p:np.array([p[0],p[1],-p[2]])
# name: (body end, axle end); sides s=+1 right, -1 left
LOWF=dict(b=V(.62,.598,.46),a=V(-.045,-.070,.46));LOWR=dict(b=V(-.45,.590,.46),a=V(.045,-.070,.46))
UPF=[dict(b=V(.96,.715,.300),a=V(-.070,.155,.270)),dict(b=V(.96,.715,-.300),a=V(-.070,.155,-.26))]
UPR=[dict(b=V(-.79,.655,.262),a=V(.070,.140,.262)),dict(b=V(-.79,.655,-.255),a=V(.070,.140,-.024))]
TRACK=dict(b=V(XF+.165,.672,-.40),a=V(.165,.150,.306))
COILF=dict(b=V(XF-.035,1.155,.536),a=V(-.035,.080,.514));COILR=dict(b=V(XR+.12,.998,.544),a=V(.12,-.045,.626))
SHOCKF=dict(b=V(XF+.110,1.160,.536),a=V(.105,.094,.514));SHOCKR=dict(b=V(XR-.12,.992,.544),a=V(-.12,-.047,.626))      # the hoop at the back stays under the body's seat (y 1.072)
SEAT0,SEAT1=.185,.048                          # the coil stands this far above the lower eye and ends this far under the upper one, on the line between them
# steering: on the right knuckle, wheel frame (the left one mirrored in z)
TIE=V(.196,-.066,-.166);DRAG=V(.232,.012,-.182)
PIT=dict(c=V(1.935,.600,-.300),L=.170,rest=-.17)         # pitman arm: its axis (upright), length, angle at rest: the ball of the drag link is at c + L*(-cos f, 0, sin f); the arm itself lies UP above it
PIT_UP=.049
DAMP=dict(b=V(1.965,.612,.345),t=.80,lift=.047)                    # steering damper: on the frame, and on the drag link at this share of its length from the knuckle
# differentials and shafts
DIFF_F,DIFF_R=.22,.16                                     # z of the housings
PINF=V(-.262,.012,.22);PINR=V(.262,.012,.16)              # middle of the joint at the pinion, axle frame
CASEF=V(.285,.690,.22);CASER=V(-.235,.735,.020)           # middle of the joint at the transfer case, body frame
HOSEF=dict(b=V(1.318,.905,.440),a=V(-.098,.158,-.142));HOSER=dict(b=V(-1.10,.795,.13),a=V(.055,.062,.052))   # brake hoses; front: a is on the right knuckle (wheel frame)
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
class Pose:
    """wheel heights over rest (front right, front left, rear right, rear left) and the steering angle (turning about y: + turns the front of the wheels to the left, towards -z)"""
    def __init__(s,fr=0.,fl=0.,rr=0.,rl=0.,steer=0.):
        s.steer=steer;s.ax={}
        for k,x,a,b in(('F',XF,fr,fl),('R',XR,rr,rl)):
            roll=math.asin((a-b)/(2*HZ));s.ax[k]=(V(x,Y0+(a+b)/2,0),rx(-roll))       # right end up: z axis tips up
    def axle(s,k,p):c,R=s.ax[k];return c+R@np.asarray(p,float)
    def wheel(s,k,side):return s.axle(k,(0,0,HZ*side)),s.ax[k][1]@(ry(s.steer) if k=='F' else np.eye(3))
    def knuckle(s,side,p):o,R=s.wheel('F',side);return o+R@(np.asarray(p,float) if side>0 else mz(p))
    def pitman(s):
        """the pitman arm's angle, so that the drag link keeps its length"""
        D=s.knuckle(1,DRAG);c,L=PIT['c'],PIT['L'];e=lambda f:c+L*np.array([-math.cos(f),0,math.sin(f)]);r=np.linalg.norm(Pose0().knuckle(1,DRAG)-(c+L*np.array([-math.cos(PIT['rest']),0,math.sin(PIT['rest'])])))
        F=np.linspace(-1.35,1.35,541);g=np.array([np.linalg.norm(D-e(f))-r for f in F]);i=np.where(g[:-1]*g[1:]<=0)[0];j=i[np.argmin(np.abs(F[i]-PIT['rest']))] if len(i) else int(np.argmin(np.abs(g)));f=F[j] if not len(i) else F[j]-g[j]*(F[j+1]-F[j])/(g[j+1]-g[j]+1e-12);return f,e(f),D
def Pose0():return Pose()
STOPF,STOPR=(.044,.4445),(0.,.405)                        # bump stops: x from the axle, z (each side); they touch at full bump
# the coils' measures: middle of the wire, wire, turns
WIREF=dict(R=.0660,r=.0072,turns=6.2);WIRER=dict(R=.0480,r=.0070,turns=7.2)
TILT=-.085                                                 # the upper brackets at the back lean this far (about x, right side) with their springs
