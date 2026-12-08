import argparse
import os
import shutil
import struct
import sys

SKIP_DIRS = {
    "Lib/test", "Lib/idlelib", "Lib/lib2to3", "Lib/turtledemo", "Lib/ensurepip",
    "Lib/distutils", "Lib/site-packages", "Doc", "include", "libs", "Scripts", "share",
    "Lib/unittest/test", "Lib/__pycache__",
}
PACKAGES = ("PIL", "openpyxl", "et_xmlfile")


def copy_runtime(src, dst):
    for name in os.listdir(src):
        path = os.path.join(src, name)
        if name in ("Doc", "include", "libs", "Scripts", "share", "__pycache__"):
            continue
        if os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                rel = os.path.relpath(root, src).replace("\\", "/")
                if rel in SKIP_DIRS:
                    dirs[:] = []
                    continue
                target = os.path.join(dst, rel)
                os.makedirs(target, exist_ok=True)
                for f in files:
                    if f.endswith(".pyc"):
                        continue
                    shutil.copy2(os.path.join(root, f), os.path.join(target, f))
        else:
            shutil.copy2(path, os.path.join(dst, name))


def copy_packages(src, dst):
    site = os.path.join(src, "Lib", "site-packages")
    out = os.path.join(dst, "Lib", "site-packages")
    os.makedirs(out, exist_ok=True)
    for name in PACKAGES:
        p = os.path.join(site, name)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(out, name), dirs_exist_ok=True)


def build_layout(dst, app_name, tag):
    lib = os.path.join(dst, "Lib")
    dlls = os.path.join(dst, "DLLs")
    tcl = os.path.join(dst, "tcl")
    runtime = os.path.join(dst, "runtime")
    os.makedirs(runtime, exist_ok=True)
    for folder in (lib, dlls, tcl):
        if os.path.isdir(folder):
            shutil.move(folder, os.path.join(runtime, os.path.basename(folder)))
    script = os.path.join(dst, "jws_viewer.py")
    if os.path.exists(script):
        shutil.move(script, os.path.join(runtime, "jws_viewer.py"))
    pth = os.path.join(dst, "python%s._pth" % tag)
    with open(pth, "w", encoding="utf-8") as fh:
        fh.write("runtime\\Lib\nruntime\\Lib\\site-packages\nruntime\\DLLs\nimport site\n")
    exe = os.path.join(dst, "pythonw.exe")
    if os.path.exists(exe):
        shutil.copy2(exe, os.path.join(dst, app_name))
        os.remove(exe)
    plain = os.path.join(dst, "python.exe")
    if os.path.exists(plain):
        os.remove(plain)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--python", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="JWS数据读取器.exe")
    ap.add_argument("--script", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "jws_viewer.py"))
    args = ap.parse_args()

    src = os.path.abspath(args.python)
    dst = os.path.abspath(args.out)
    if not os.path.exists(os.path.join(src, "python.exe")):
        print("not a python installation:", src)
        return 1
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)

    tag = "%d%d" % sys.version_info[:2]
    dll = [f for f in os.listdir(src) if f.startswith("python") and f.endswith(".dll")]
    if dll:
        parts = dll[0].replace(".dll", "").replace("python", "")
        if parts.isdigit():
            tag = parts

    copy_runtime(src, dst)
    copy_packages(src, dst)
    shutil.copy2(os.path.abspath(args.script), os.path.join(dst, "jws_viewer.py"))
    here = os.path.dirname(os.path.abspath(__file__))
    shutil.copy2(os.path.join(here, "sitecustomize.py"),
                 os.path.join(dst, "Lib", "site-packages", "sitecustomize.py"))
    build_layout(dst, args.name, tag)
    print("built:", dst)
    print("entry :", os.path.join(dst, args.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
