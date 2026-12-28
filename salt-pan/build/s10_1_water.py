"""Step 10, part 1. The laptop's own painter for the ground and the water (Medium, High and Ultra): src/sheet_lap.glsl goes into src/sheet.js beside the phone's, which stays as it is."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def apply(r,S):
    gl=open(SRC+'sheet_lap.glsl',encoding='utf8').read()
    assert '`' not in gl and '\\' not in gl and '${' not in gl
    r("'@@SHEET_LAP@@'",'`'+gl+'`')
