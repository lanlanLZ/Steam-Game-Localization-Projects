import sys

# nsz captures `argv = sys.argv` at import time and checks len(argv) > 1,
# so set the CLI arguments BEFORE importing nsz.
sys.argv = [
    "nsz", "-D",
    "-o", r"__WORKSPACE__/NS_35MM/1.0.3",
    "--keys", r"__PROJECT_ROOT__/04_工具/keys.txt",
    r"__USER_HOME__/Downloads/35MM/1.0.3单独补丁/35MM [0100E640142A2800]v196608.nsz",
]

sys.path.insert(0, r"__PROJECT_ROOT__/04_工具/nsz_pkg")
import nsz


class _Val:
    def __init__(self, v=0):
        self.value = v


class _Lock:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _DummyManager:
    def Value(self, t, v):
        return _Val(v)

    def Lock(self):
        return _Lock()

    def list(self):
        return []

    def Queue(self):
        return []

    def dict(self):
        return {}


class _Counter:
    def __init__(self, mgr, initval=0):
        self._v = initval

    def set(self, n):
        self._v = n

    def increment(self):
        self._v += 1

    def decrement(self):
        self._v -= 1

    def value(self):
        return self._v


nsz.Manager = lambda: _DummyManager()
nsz.Counter = _Counter

if __name__ == "__main__":
    nsz.main()
