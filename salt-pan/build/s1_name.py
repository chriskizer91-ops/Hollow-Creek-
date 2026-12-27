"""Step 1. The new name, the new face and a save place of its own.
SALT PAN, signed NOIZY STUDIO PRODUCTIONS; the film's picture on the title; night violet for ground, turquoise and magenta where the old game had gold;
saves under saltpan: so that Hollow Creek's own saves are never touched. Must run first: raw() goes by the line numbers of version 11."""
import re,base64,colorsys,os
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD='Salt Pan · step %s'; STEP='1'
def hue(r,g,b):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255); d=h*360
    if s<.06: return r,g,b
    if l<.30 and s>.08 and 90<=d<=215: d,s=248,min(1,max(s,.34)*1.25)                       # dark green ground: night violet
    elif 16<=d<=62:
        if l>.86: d,s=262,s*.9                                                                  # cream lettering: lilac white
        elif s>.42: d,s,l=186,min(1,s*.92),l*.98 if l>.6 else l                                   # gold: turquoise
        else: d=258                                                                               # sand and brown greys
    elif (d<16 or d>350) and s>.5: d=334                                                         # red and rust: magenta
    r,g,b=colorsys.hls_to_rgb(d/360,l,s); return tuple(int(round(v*255)) for v in (r,g,b))
def tint(t):
    def hx(m):
        q=m.group(1); n=len(q)
        if n in(3,4): return m.group(0)                                                         # short ones are greys and whites
        if n not in(6,8): return m.group(0)
        return '#%02x%02x%02x'%hue(*(int(q[i:i+2],16) for i in (0,2,4)))+q[6:]
    t=re.sub(r'#([0-9a-fA-F]{3,8})\b',hx,t)
    return re.sub(r'rgba?\((\d+),(\d+),(\d+)',lambda m:m.group(0).split('(')[0]+'(%d,%d,%d'%hue(*(int(m.group(i)) for i in(1,2,3))),t)
def raw(s):
    L=s.split('\n')
    def rng(a,b):
        for i in range(a-1,b):
            if len(L[i])<20000: L[i]=tint(L[i])
    rng(2,29); rng(46,1074)              # the page's own style
    rng(20700,20760); rng(21092,21460); rng(25722,25788); rng(26564,26822)         # what the instruments, the maps and the cards draw with
    s='\n'.join(L); cov=base64.b64encode(open(HERE+'/art/cover.webp','rb').read()).decode()
    s,n=re.subn(r'(--hc-cover:url\("data:image/webp;base64,)[A-Za-z0-9+/=]+',lambda m:m.group(1)+cov,s); assert n==1
    n=s.count("'hollow:"); assert n>30; s=s.replace("'hollow:","'saltpan:").replace("'hc1:","'saltpan:")
    return s
MARK='<svg viewBox="0 0 55 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 11A10.5 10.5 0 0 1 38 11" fill="currentColor" stroke="none"/><path d="M3 13.6H52M11 16.6H44M20 19.2H35"/></svg>'
def apply(r,S):
    r('<title>Hollow Creek 11 · Redline County</title>','<title>SALT PAN</title>')
    r('content:"REDLINE COUNTY"','content:"SALT PAN"')
    r("const ML_BUILD='Redline County · Hollow Creek · 11';","const ML_BUILD='Salt Pan · step 1';")
    r("if(h)h.innerHTML='Redline County <small class=\"tagw\">Hollow Creek</small>';","if(h)h.innerHTML='Salt Pan <small class=\"tagw\">Noizy Studio Productions</small>';")
    r("document.title='Redline County: Hollow Creek';","document.title='SALT PAN';")
    r('<h1 class="rcWord" aria-label="Redline County"><b>REDLINE</b><em>COUNTY</em></h1>','<h1 class="rcWord" aria-label="Salt Pan"><b>SALT</b><em>PAN</em></h1>')
    r('<div class="hcEdition"><svg viewBox="0 0 55 20" fill="currentColor"><path d="M0 19L16 4L21 9L29 0L38 11L42 7L55 19L42 12L38 16L30 7L33 15L27 10L16 20L19 13L15 10Z"/></svg>Hollow Creek</div>','<div class="hcEdition">'+MARK+'Noizy Studio Productions</div>')
    r("'Open country: grass, dunes, water, mud and salt. Go get the shot.'","'A small island, and flooded salt all the way round it. Go and see where it ends.'")
    r("['HOLLOW CREEK',0,0,PAL.gold]","['THE ISLAND',0,0,PAL.gold]"); s=S()
    m=re.search(r"\['HOLLOW CREEK',0,0,'(#[0-9a-f]+)'\]",s) or re.search(r"\['HOLLOW CREEK',0,0,'(#[0-9a-f]+)'\]",s); r(m.group(0),m.group(0).replace('HOLLOW CREEK','THE ISLAND'))
    r("const name='Hollow-Creek-'+APP.tod+'-'","const name='Salt-Pan-'")
    r('Hollow Creek ${O.ver}','Salt Pan ${O.ver}')
    s=S(); i=s.index("amber:hx('#ffb040'),gold:hx('#ffd84a')"); r("amber:hx('#ffb040'),gold:hx('#ffd84a')","amber:hx('#ff5cb0'),gold:hx('#5fe6f2')")
    # the title: wide letters, the credit always to be read (on a phone held sideways the old game hid that line)
    r('</style>\n<style>/* Chakra','</style>\n<style>/* Chakra') if '</style>\n<style>/* Chakra' in s else None
    css='''
/* SALT PAN: its own title */
#mlTitle h1.rcWord{flex-direction:row!important;gap:.26em;font:700 clamp(40px,min(5.6vw,9.4vh),92px)/.95 'Chakra Petch'!important;letter-spacing:.09em!important;white-space:nowrap}
#mlTitle h1.rcWord b{color:#f4f0ff}#mlTitle h1.rcWord em{font-style:normal;color:#5fe6f2}
#loading:before{font:700 clamp(44px,8vw,112px)/.9 'Chakra Petch';letter-spacing:.1em;color:#f4f0ff}
#mlTitle:before{background-size:max(122vw,230vh) auto;background-position:0 58%}
#mlTitle:after{background:linear-gradient(90deg,#07061ef2,#0b0a28d0 24%,#0d0b2e7a 38%,transparent 55%),linear-gradient(0deg,#06051aa0,transparent 18%)}
.hcEdition{color:#ff8fc9;letter-spacing:.22em!important}.hcEdition svg{color:#ff5cb0}
@media(max-height:540px) and (orientation:landscape){#mlTitle h1.rcWord{font-size:clamp(26px,10vh,42px)!important}.hcEdition{display:flex!important;font-size:9.5px!important;margin:.1em 0 .9vh!important}#mlTitle .mlT{padding:2px 0 6px}}
@media(max-aspect-ratio:10/11){#mlTitle h1.rcWord{justify-content:center;font-size:clamp(40px,12.6vw,64px)!important;width:auto!important}#mlTitle:before{background-size:auto max(56vh,72vw);background-position:47% top}#mlTitle:after{background:linear-gradient(0deg,#07061e 0%,#07061e 50%,#07061ebb 57%,transparent 76%)}}
'''
    a="@media(prefers-reduced-motion:reduce){#mlTitle:before,#loading:after{animation:none}}"
    r(a,a+css)
