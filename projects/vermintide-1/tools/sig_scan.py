import sys, os, mmap, tempfile, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
tmpdir = tempfile.gettempdir()
files = []
for root, dirs, fs in os.walk(tmpdir):
    for f in fs:
        if f.startswith("bundle_") and f.endswith(".bin"):
            files.append(os.path.join(root,f))
for fp in files:
    with open(fp,'rb') as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        print(os.path.basename(fp), len(mm))
        for sig, name in [(b'DDS ','DDS'), (b'OTTO','OTTO'), (b'ttcf','ttcf'), (b'\x00\x01\x00\x00\x00','ttf?'), (b'RIFF','RIFF')]:
            cnt = 0; i = mm.find(sig)
            while i != -1 and cnt < 5:
                cnt += 1; i = mm.find(sig, i+1)
            print("  ", name, cnt)
        mm.close()
