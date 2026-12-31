#!/usr/bin/env python3
"""Wait for real wall time to clear generated inputs on a WSL host with observed 12.5s backwards jumps. Never touches files/the clock or bypasses Meson validation."""
import os, time, sys
from pathlib import Path
meson,*args=sys.argv[1:]
assert Path(meson).is_file()
if args and args[0]=='setup':
  check=[]
  for i,arg in enumerate(args):
    if arg in ('--native-file','--cross-file'):check.append(Path(args[i+1]))
    elif arg.startswith(('--native-file=','--cross-file=')):check.append(Path(arg.split('=',1)[1]))
  if check:
    if not all(x.is_file() for x in check):raise SystemExit('Missing Meson build configuration input')
    t0=time.monotonic();ma=max(x.stat().st_mtime_ns for x in check)
    # >12.5s observed peak backward jump, plus 3.5s margin; use monotonic only for timeout.
    while time.time_ns() < ma+16_000_000_000:
      if time.monotonic()-t0>90:raise SystemExit('Unstable WSL wall clock: native/cross files remain in future after 90s; refusing to bypass Meson checks.')
      time.sleep(.25)
    print('WSL input settled; invoking unchanged Meson, elapsed seconds:',round(time.monotonic()-t0,1),flush=True)
os.execv(sys.executable,[sys.executable,meson,*args])
