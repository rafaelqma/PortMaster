from pathlib import Path
import hashlib, io, tarfile, urllib.request, os
root=Path('/home/player/ports/clockwind-a33')
root.mkdir(exist_ok=True)
os.chdir(root)
deps={
  "libmodplug1": [
    "pool/main/libm/libmodplug/libmodplug1_0.8.9.0-3+b2_armhf.deb",
    "afac883b67cf8f0ca4a2abbb1354d9400b1e803fdb669dd5089a219d5d72f876"
  ],
  "libogg0": [
    "pool/main/libo/libogg/libogg0_1.3.5-3+b2_armhf.deb",
    "2c74bc6d76ea135e436cb340e8b6f168f4ad9cdb26db7a3e3de4f4bb18daaaa7"
  ],
  "libtheora0": [
    "pool/main/libt/libtheora/libtheora0_1.2.0~alpha1+dfsg-6_armhf.deb",
    "554ed22e2375b52bc3b0e624ef8d5676d1008dc7d5ed357280fe53b4fff48bf5"
  ],
  "libvorbis0a": [
    "pool/main/libv/libvorbis/libvorbis0a_1.3.7-3_armhf.deb",
    "b4bf67f3a196e37e1fcc4ae98780ae6bdb152acc1901a704d75e0d01b264f73d"
  ],
  "libvorbisfile3": [
    "pool/main/libv/libvorbis/libvorbisfile3_1.3.7-3_armhf.deb",
    "eb2ca6edbcfe096f7bbe4a1671a107a650b7984dbea84b9d954ee6c3b33e40be"
  ],
  "love": [
    "pool/main/l/love/love_11.5-2_armhf.deb",
    "9ffb92ad9e05b78c37657154c54a7d1b2c74083c10956ac0f309bc17c83b1666"
  ],
  "libluajit-5.1-2": [
    "pool/main/l/luajit/libluajit-5.1-2_2.1.0+openresty20250117-2_armhf.deb",
    "0dc1876c6c598636b68b64069eca3dd154809295b710e5151f9a615895ef5463"
  ],
  "libmpg123-0t64": [
    "pool/main/m/mpg123/libmpg123-0t64_1.32.10-1+deb13u1_armhf.deb",
    "61ce46da20a4ecf3e5c70b43560c96b5a08c00f6315b7df5962c390734190bdf"
  ],
  "libopenal1": [
    "pool/main/o/openal-soft/libopenal1_1.24.2-1_armhf.deb",
    "0e5177d6346f165e50600521f8c1ccc2f88f180539e485b85c5fa484fd3200ca"
  ],
  "libtheoradec1": [
    "pool/main/libt/libtheora/libtheoradec1_1.2.0~alpha1+dfsg-6_armhf.deb",
    "475c5d8e9f460c43fa8f051ea91eac3081c2f33283d1a2b0648c3809470bd7ba"
  ],
  "libtheoraenc1": [
    "pool/main/libt/libtheora/libtheoraenc1_1.2.0~alpha1+dfsg-6_armhf.deb",
    "ad5b3a49aa0731e7fb4c2ede687ae48d81c7803a072064b910805a07b03b83dc"
  ],
  "libcairo2": [
    "pool/main/c/cairo/libcairo2_1.18.4-1+b1_armhf.deb",
    "6f9a37878b11b4fe703992b340bab40f4898c61b393c6bb889089d241c835ccd"
  ],
  "libfontconfig1": [
    "pool/main/f/fontconfig/libfontconfig1_2.15.0-2.3_armhf.deb",
    "4412d91a1804bc237850ad56824e3233e867ebb9626b52a86d9a71105c21aee9"
  ],
  "libbsd0": [
    "pool/main/libb/libbsd/libbsd0_0.12.2-2_armhf.deb",
    "9c0d043ee895b508ea8aad3c08501be6e05343a3a2148139d0569020f0fd06b8"
  ],
  "libmd0": [
    "pool/main/libm/libmd/libmd0_1.1.0-2+b1_armhf.deb",
    "b0defe39166ab5308b9d234f81fc5b473ee562003413506549d2b96037182827"
  ],
  "libx11-6": [
    "pool/main/libx/libx11/libx11-6_1.8.12-1_armhf.deb",
    "089be6f36bc43a1d37c3f9f02a16e71bfb874269cb1928cb4febb396c4917170"
  ],
  "libxau6": [
    "pool/main/libx/libxau/libxau6_1.0.11-1_armhf.deb",
    "1737feac1d2c51e0900006f5e74788ec6f30b96959b90b35f63c01d7a22cd4ba"
  ],
  "libxcb-render0": [
    "pool/main/libx/libxcb/libxcb-render0_1.17.0-2+b1_armhf.deb",
    "709c1685423e28f16a19c4cff4fcf3720ea0966b192651e810258acc3e691840"
  ],
  "libxcb-shm0": [
    "pool/main/libx/libxcb/libxcb-shm0_1.17.0-2+b1_armhf.deb",
    "bffae60442256cb2bab198933ff53643a0b27beb7b9f8f567ab8fd6842bd57b0"
  ],
  "libxcb1": [
    "pool/main/libx/libxcb/libxcb1_1.17.0-2+b1_armhf.deb",
    "2b82ee239a1429ceca8a6442fdda9739ee1e423fbcfcf74682a62ffd90a8e985"
  ],
  "libxdmcp6": [
    "pool/main/libx/libxdmcp/libxdmcp6_1.1.5-1_armhf.deb",
    "e801eb04b7eecd257096a612985646588b578e715012cdc929b6c955ccc40836"
  ],
  "libxext6": [
    "pool/main/libx/libxext/libxext6_1.3.4-1+b3_armhf.deb",
    "7af32ae48512aa664664ab4a1c1669d8d7ccdbb1f8416627799723c8517f43c8"
  ],
  "libxrender1": [
    "pool/main/libx/libxrender/libxrender1_0.9.12-1_armhf.deb",
    "350cd7a3b856324787ffc7cb0038220d2dc3f2375fb704df70fb9e8adeaad36b"
  ],
  "libpixman-1-0": [
    "pool/main/p/pixman/libpixman-1-0_0.44.0-3_armhf.deb",
    "e1f0da1b865cb0944136c782dd6e2a19eb2d0976235a07f18ae8156dc51d3289"
  ]
}
for pkg,(url,sha) in deps.items():
    print(pkg,flush=True)
    marker=Path(pkg+'.ok')
    if marker.is_file() and marker.read_text()==sha: continue
    blob=urllib.request.urlopen('https://deb.debian.org/debian/'+url,timeout=30).read()
    if hashlib.sha256(blob).hexdigest()!=sha: raise ValueError(pkg)
    off=8
    while off<len(blob):
        h=blob[off:off+60]
        size=int(h[48:58])
        off+=60
        if h.startswith(b'data.tar'): break
        off+=size+size%2
    with tarfile.open(fileobj=io.BytesIO(blob[off:off+size])) as t:
        for ent in t.getmembers():
            f=Path(ent.name)
            if f.name=='copyright' and ent.isfile():
                Path(pkg+'.copyright').write_bytes(t.extractfile(ent).read())
            if (f.name.startswith('love') and f.parent.as_posix()=='usr/bin') or (f.parent.as_posix().startswith('usr/lib/arm-linux-gnueabihf') and '.so' in f.name):
                if ent.isfile() or ent.issym():
                    dest=Path(f.name)
                    dest.write_bytes(t.extractfile(ent).read())
                    dest.chmod(0o755)
    marker.write_text(sha)
print("LÖVE ARM32 pronto")
