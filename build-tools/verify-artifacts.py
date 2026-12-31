#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Independently inspect this release on a build host. No router access, no writes to any image."""
from pathlib import Path
import argparse, hashlib, re, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode=True
from inspect_fit_payloads import call,inspect,kids,prop,tool
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(ok,msg):
 if not ok:raise SystemExit(msg)
def walk(p,node='/'):
 yield node
 for x in kids(p,node):yield from walk(p,node.rstrip('/')+'/'+x)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('release_assets',type=Path);args=ap.parse_args()
 a=args.release_assets.resolve();r=Path(__file__).resolve().parents[1]
 entries=[]
 for l in (r/'checksums/firmware.sha256').read_text().splitlines():
  h,n=l.split(None,1);n=n.strip();check(re.fullmatch(r'openwrt-mediatek-filogic-netcore_n30-pro-[\w.-]+\.(?:itb|bin|fip)',n)!=None,'Invalid filename');check(digest(a/n)==h,'Wrong SHA-256: '+n);entries.append(a/n)
 check(len(entries)==4,'Expected four release files')
 for f in entries:
  if f.suffix=='.fip':
   info=call(tool('fiptool'),'info',f);check(b'BL31' in info and b'BL33' in info and b'netcore,n30-pro' in f.read_bytes(),'FIP does not carry the expected components/board')
  elif f.suffix=='.itb':
   which='initramfs' if f.name.endswith('-initramfs.itb') else 'sysupgrade'
   z=inspect(f,which);check(z['defaultConfiguration']=='config-1','Wrong default FIT configuration')
   nodes=kids(f,'/images');candidates=[(i,k) for i,k in enumerate(nodes) if prop(f,'/images/'+k,'type')=='flat_dt']
   check(len(candidates)==1,'Expected one DTB')
   with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)/'board.dtb';call(tool('dumpimage'),'-T','flat_dt','-p',str(candidates[0][0]),'-o',d,f)
    check(prop(d,'/','model')=='Netcore N30 Pro' and 'netcore,n30-pro' in prop(d,'/','compatible').split(),'Wrong board');
    parts=[k for k in walk(d) if k.endswith('/partition@580000')]
    check(len(parts)==1 and [int(x,16) for x in prop(d,parts[0],'reg','x').split()]==[0x580000,0x7a80000],'Unexpected UBI bounds')
    if which=='sysupgrade':
     files=[i for i,k in enumerate(nodes) if prop(f,'/images/'+k,'type')=='filesystem'];check(len(files)==1,'rootfs missing')
     sq=Path(tmp)/'rootfs.squashfs';call(tool('dumpimage'),'-T','flat_dt','-p',str(files[0]),'-o',sq,f)
     listing=call(tool('unsquashfs'),'-processors','1','-lln',sq).decode()
     for token in ['squashfs-root/usr/sbin/wpad\n','squashfs-root/usr/sbin/hostapd -> wpad','squashfs-root/usr/sbin/wpa_supplicant -> wpad','squashfs-root/usr/bin/wg\n','squashfs-root/usr/sbin/dnsmasq\n','squashfs-root/www/cgi-bin/luci\n']:
      check(token in listing,'Required rootfs item missing: '+token.strip())
 print('PASS: all four published SHA-256s; BL31/BL33 FIP; both FITs, payload digests, exact target DTBs, raw UBI geometry; actual SquashFS applications. Offline, no hardware test.')
if __name__=='__main__':
 check(__debug__,'Run without python -O; all integrity assertions must be enabled.')
 main()
