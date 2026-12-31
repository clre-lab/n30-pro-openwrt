#!/usr/bin/python3
"""Use Ninja's real upstream dry-run diagnostics. Wait for reconfiguration inputs, never alter timestamps/artifacts or bypass validation."""
import os,re,sys,time,subprocess
from pathlib import Path
real,*a=sys.argv[1:]
if '-t' in a or '--version' in a or '-n' in a:sys.exit(0)
d=Path.cwd()
for i,x in enumerate(a):
 if x=='-C' and i+1<len(a):d=Path(a[i+1])
 elif x.startswith('-C') and len(x)>2:d=Path(x[2:])
d=d.resolve()
if not (d/'CMakeCache.txt').is_file() or not (d/'build.ninja').is_file():sys.exit(0)
out=subprocess.run([real,'-C',str(d),'-n','-d','explain','build.ninja'],capture_output=True,text=True,timeout=12)
m=re.search(r'(?m)^ninja explain: output build\.ninja older than most recent input (.+?) \((\d+) vs (\d+)\)\s*$',out.stderr)
if not m:sys.exit(0)
old,nw=map(int,m.group(2,3))
if not 0<old<nw:sys.exit(0)
t0=time.monotonic()
while time.time_ns()<nw+16_000_000_000:
 if time.monotonic()-t0>90:raise SystemExit("WSL clock has not caught up with CMake input in 90 seconds; keeping all upstream checks.")
 time.sleep(.25)
if time.monotonic()-t0>.2:print('WSL CMake input settled normally after',round(time.monotonic()-t0,1),'seconds.',flush=True)
