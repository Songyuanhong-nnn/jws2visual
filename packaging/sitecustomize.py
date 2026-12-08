import os
import sys

_BOOT_NAME = os.path.basename(sys.executable).lower()

if _BOOT_NAME.startswith("jws") and not os.environ.get("JWS_BOOT_DONE"):
    _here = os.path.dirname(os.path.abspath(sys.executable))
    _tcl = os.path.join(_here, "runtime", "tcl")
    if os.path.isdir(_tcl):
        os.environ.setdefault("TCL_LIBRARY", os.path.join(_tcl, "tcl8.6"))
        os.environ.setdefault("TK_LIBRARY", os.path.join(_tcl, "tk8.6"))
    _script = os.path.join(_here, "runtime", "jws_viewer.py")
    if not os.path.exists(_script):
        _script = os.path.join(_here, "jws_viewer.py")
    if os.path.exists(_script):
        os.environ["JWS_BOOT_DONE"] = "1"
        _args = []
        for _a in sys.argv:
            if _a.lower().endswith((".jws", ".jwb")) and os.path.exists(_a):
                _args.append(_a)
            elif os.path.isdir(_a):
                _args.append(_a)
        sys.argv = [_script] + _args
        import runpy
        runpy.run_path(_script, run_name="__main__")
        raise SystemExit
