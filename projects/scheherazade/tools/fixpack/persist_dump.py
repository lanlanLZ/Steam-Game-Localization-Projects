# -*- coding: utf-8 -*-
import zlib, pickle, sys, cStringIO
path = sys.argv[1]
data = open(path, 'rb').read()
print("size %d magic %s" % (len(data), data[:4].encode('hex')))
try:
    raw = zlib.decompress(data)
    print("zlib ok, raw %d" % len(raw))
except Exception, e:
    raw = data
    print("no zlib %s" % e)

class Stub(object):
    def __init__(self, *a, **k):
        pass
    def __setstate__(self, st):
        self._state = st

class U(pickle.Unpickler):
    def find_class(self, mod, name):
        return type(str(name), (Stub,), {})

obj = U(cStringIO.StringIO(raw)).load()
print("type %s" % type(obj))
if isinstance(obj, dict):
    for k in sorted(obj.keys()):
        v = obj[k]
        if hasattr(v, '_state'):
            st = v._state
            if isinstance(st, dict):
                info = {}
                for kk, vv in st.items():
                    if kk == 'language' or kk == 'fullscreen' or kk == 'physical_size':
                        info[kk] = vv
                print("key %r -> %s state(lang/fs/ps)=%r" % (k, type(v).__name__, info))
            else:
                print("key %r -> %s state=%r" % (k, type(v).__name__, str(st)[:100]))
        else:
            print("key %r = %r" % (k, str(v)[:100]))
