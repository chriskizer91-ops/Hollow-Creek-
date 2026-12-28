"""A take as a file (src/takes_file.js): TAKES.save() and TAKES.load(), so that another page, in another browser, makes exactly the same drive again.
It stands inside TAKES, right before its end, and needs t2_takes.py. Nothing of it runs until it is asked."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
def apply(r,S):
    end="\nreturn S;})();\n/* ---------- one frame of driving ---------- */\n"
    r(end,"\n"+open(SRC+'takes_file.js',encoding='utf8').read().rstrip('\n')+end)
