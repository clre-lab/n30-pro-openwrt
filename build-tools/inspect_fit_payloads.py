#!/usr/bin/python3
"""Verify hashes and inspect inline/external FIT payloads produced by a pinned local build."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess, sys, tempfile, zlib
work=Path(os.environ.get('TMPDIR',tempfile.gettempdir()))
def tool(n):
 p=shutil.which(n)
 if p:return p
 raise RuntimeError('Missing required verification tool on PATH: '+n)
def call(*args):return subprocess.run(list(map(str,args)),check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
def prop(path,node,key,fmt='s'):return call(tool('fdtget'),'-t',fmt,path,node,key).decode().strip()
def kids(path,node):return call(tool('fdtget'),'-l',path,node).decode().splitlines()
def filehash(path,algo):
 with path.open('rb') as f:
  if algo=='crc32':
   checksum=0
   for buf in iter(lambda:f.read(131072),b''):checksum=zlib.crc32(buf,checksum)
   return (checksum & 0xffffffff).to_bytes(4,'big')
  if algo not in {'sha1','sha256','sha384','sha512'}:raise RuntimeError('unhandled hash: '+algo)
  return hashlib.file_digest(f,algo).digest()
def inspect(img,which):
 assert which in ('fixture','initramfs','sysupgrade')
 cfg=prop(img,'/configurations','default');assert cfg in kids(img,'/configurations')
 cfgp='/configurations/'+cfg
 nodes=kids(img,'/images');assert nodes
 result={}
 with tempfile.TemporaryDirectory(dir=work,prefix='verify-fit-') as td:
  for i,n in enumerate(nodes):
   loc='/images/'+n;kind=prop(img,loc,'type'); bin=Path(td)/(str(i)+'.bin')
   call(tool('dumpimage'),'-T','flat_dt','-p',str(i),'-o',bin,img)
   assert bin.stat().st_size and bin.stat().st_size < 256*2**20
   hashes={}
   for c in kids(img,loc):
    if not c.startswith('hash'):continue
    alg=prop(img,loc+'/'+c,'algo');expected=bytes(int(v,16) for v in prop(img,loc+'/'+c,'value','bx').split())
    assert expected==filehash(bin,alg),f'wrong embedded hash: {n} ({alg})'
    hashes[alg]=expected.hex()
   assert {'sha1','sha256','sha384','sha512'}.intersection(hashes),f'no digest for {n}'
   rec={'type':kind,'bytes':bin.stat().st_size,'sha256':filehash(bin,'sha256').hex(),'matchedEmbeddedHashes':hashes}
   if kind in ('kernel','flat_dt','ramdisk','filesystem'):
    ref={'kernel':'kernel','flat_dt':'fdt','ramdisk':'ramdisk','filesystem':'loadables'}[kind]
    assert n in prop(img,cfgp,ref).split(),f'{n} not referenced by default {cfg}'
   if kind=='filesystem' and which=='sysupgrade':
    with bin.open('rb') as f:assert f.read(4)==b'hsqs','expected real squashfs rootfs'
    data=call(tool('unsquashfs'),'-s',bin).decode(errors='replace')
    assert 'squashfs' in data.lower(),data
    release=call(tool('unsquashfs'),'-processors','1','-cat',bin,'etc/openwrt_release').decode(errors='replace')
    assert 'mediatek/filogic' in release,release
    paths=call(tool('unsquashfs'),'-processors','1','-l',bin).decode(errors='replace').splitlines()
    canonical={p.removeprefix('squashfs-root/') for p in paths}
    # Check actual payload, not just package selection. Path varies for some other packages.
    for req in ('usr/bin/wg','usr/sbin/dnsmasq'):
     assert req in canonical,'expected executable not in squashfs: '+req
    rec['squashfs']={'targetRelease':[x for x in release.splitlines() if x.startswith('DISTRIB_TARGET=')],'confirmedFiles':sorted({'usr/bin/wg','usr/sbin/dnsmasq'}.intersection(canonical)),'superblock':data.splitlines()[:4]}
   result[n]=rec
 kinds={v['type'] for v in result.values()}
 if which!='fixture':
  assert {'kernel','flat_dt'}<=kinds
  assert ('filesystem' if which=='sysupgrade' else 'ramdisk') in kinds
 return {'defaultConfiguration':cfg,'verifiedPayloads':result}
if __name__=='__main__':print(json.dumps(inspect(Path(sys.argv[1]),sys.argv[2]),sort_keys=True))
