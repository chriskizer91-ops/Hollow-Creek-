# stage 3: the full Studio 2 truck on the trail, and the mud on it
def apply(r,S):
    r("if(t===GAME.car&&!far&&!ML_PLAY(t)&&!mlIsStock(t)&&rcS2Drive()){const S2=s2For(t.bi);","if(t===GAME.car&&!far&&rcS2Drive()){const S2=s2For(t.bi);")
    r("s2For=function(i){mltSand();if(GAME.state==='drive')return null;","s2For=function(i){mltSand();if(GAME.state==='drive'&&!rcS2Drive())return null;")
    r("  if(!depth){carUniformsW(t,v,dirt);gl.uniform1f(u.uMudLocal,1);gl.uniform1f(u.uMudOff,0);gl.uniform1f(u.uPrevOn,1);}\n  if(S.pitch)Mb=","  if(!depth){carUniformsW(t,v,dirt);gl.uniform1f(u.uMudLocal,1);gl.uniform1f(u.uMudOff,0);gl.uniform1f(u.uPrevOn,1);if(u.uHC){gl.uniform1f(u.uHC,1);mlCoatBind(t,u);if(u.uPatBody)gl.uniform1f(u.uPatBody,mlIsStock(t)?.12:-.14);}}\n  if(S.pitch)Mb=")
    r("const w=WS[k],s=w.hp[2]<0?-1:1,st=w.front?t.steer:0;if(!depth)gl.uniform1f(u.uMudOff,w.R);\n    const x=w.hp[0]","const w=WS[k],s=w.hp[2]<0?-1:1,st=w.front?t.steer:0;if(!depth){gl.uniform1f(u.uMudOff,w.R);if(u.uHC)mlTreadBind(t,w,u);}\n    const x=w.hp[0]")
    r("uniform vec4 uRiver,uSilt,uSheet;uniform highp sampler2D uRTa;","uniform float uHC;uniform vec4 uRiver,uSilt,uSheet;uniform highp sampler2D uRTa;")
    r("  if(uMudLocal>.5&&(m==120||m==2||m==3)){\n","  if(uHC>.5)dirty=false;\n  if(uMudLocal>.5&&(m==120||m==2||m==3||uHC>.5)){\n")
    r("if(em<0.){if(ign(gl_FragCoord.xy,uFrame)>-em*(1.-uSeeX))discard;","if(em<0.){float op=-em;if(uHC>.5&&uSeeX<.01)op=mix(op,1.,.62);if(ign(gl_FragCoord.xy,uFrame)>op*(1.-uSeeX))discard;")
    r("    if(!tyre&&!glass&&uPatBody<.1){\n","    if(m==120&&!tyre&&!glass&&uPatBody<.1){\n")

def _x():
    pass
def raw(s):
    i=s.index("function drawS2World("); j=s.index("gl.uniform1f(u.uMudLocal,0)",i)
    return s[:j]+"if(u.uHC)gl.uniform1f(u.uHC,0);"+s[j:]
