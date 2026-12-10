"""用 LibreOffice 比较两份文档，输出带修订痕迹的新稿。

用法：python3 uno_compare.py <新稿> <旧稿> <输出>

必须用 LibreOffice 自带的 python3（带 uno 模块）；系统 python3 没有 uno：
  macOS  /Applications/LibreOffice.app/Contents/MacOS/python
  Linux  /usr/lib/libreoffice/program/python
端口默认 2002，可用环境变量 LO_UNO_PORT 换成空闲端口（多任务并行时必须换）。
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

try:
    import uno
    from com.sun.star.beans import PropertyValue
except ImportError:
    sys.exit("找不到 uno：请用 LibreOffice 自带的 python3 运行本脚本，系统 python 没有 uno。")


def pv(name, value):
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


def start_soffice(port, profile):
    return subprocess.Popen(["soffice", "--headless", "--norestore", "--nologo",
                             f"-env:UserInstallation={uno.systemPathToFileUrl(profile)}",
                             f"--accept=socket,host=localhost,port={port};urp;"])


def connect(port, timeout=60):
    for _ in range(timeout):
        try:
            local = uno.getComponentContext()
            resolver = local.ServiceManager.createInstanceWithContext(
                "com.sun.star.bridge.UnoUrlResolver", local)
            return resolver.resolve(
                f"uno:socket,host=localhost,port={port};urp;StarOffice.ComponentContext")
        except Exception:
            time.sleep(1)
    return None


new, old, dst = sys.argv[1], sys.argv[2], sys.argv[3]
port = int(os.environ.get("LO_UNO_PORT", "2002"))
profile = tempfile.mkdtemp(prefix="lo_profile_uno_")
proc = start_soffice(port, profile)
ctx = connect(port)

if ctx is None:
    proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
    sys.exit(f"60 秒内连不上 LibreOffice（端口 {port}）：确认 soffice 在 PATH，或用 LO_UNO_PORT 换端口")

try:
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(new), "_blank", 0, (pv("Hidden", True),))
    disp = smgr.createInstanceWithContext("com.sun.star.frame.DispatchHelper", ctx)
    disp.executeDispatch(doc.getCurrentController().getFrame(), ".uno:CompareDocuments", "", 0,
                         (pv("URL", uno.systemPathToFileUrl(old)), pv("NoAcceptDialog", True)))
    print("redlines:", doc.getRedlines().getCount() if hasattr(doc, "getRedlines") else "?")
    doc.storeToURL(uno.systemPathToFileUrl(dst), (pv("FilterName", "MS Word 2007 XML"),))
    doc.close(True)
    try:
        desktop.terminate()
    except Exception:
        pass
finally:
    try:
        proc.wait(timeout=30)
    except Exception:
        proc.kill()
    shutil.rmtree(profile, ignore_errors=True)

print("saved", dst)
