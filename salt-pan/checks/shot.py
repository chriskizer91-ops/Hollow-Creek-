"""What the checks share: the browser. Drawn by Mesa where it is installed (five times faster than Chrome's own painter)."""
import asyncio,sys,json,time,os
from playwright.async_api import async_playwright
MESA=os.path.exists('/usr/lib/x86_64-linux-gnu/libEGL_mesa.so.0')
ARGS=(['--use-gl=angle','--use-angle=gl-egl'] if MESA else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])+['--ignore-gpu-blocklist','--disable-gpu-watchdog']
ENV={**os.environ,**({'LIBGL_ALWAYS_SOFTWARE':'1','GALLIUM_DRIVER':'llvmpipe','EGL_PLATFORM':'surfaceless'} if MESA else {})}
EXE={'executable_path':'/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}
