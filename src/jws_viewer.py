import ctypes
import json
import math
import os
import struct
import sys

import tkinter as tk
from ctypes import wintypes
from tkinter import filedialog, messagebox, ttk

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font as XLFont
from PIL import Image, ImageDraw, ImageFont

MAGIC_RAW = b"L~S "
MAGIC_OLE = b"\xd0\xcf\x11\xe0"
HDR_LEN = 0x740
DPI = 300
AUTHOR = "Made by Banana"
APP_NAME = "jws2visual"
COLORS = ["navy", "firebrick", "darkgreen", "saddlebrown", "purple"]
RGB = [(20, 60, 160), (200, 40, 40), (30, 130, 60), (150, 90, 20), (110, 40, 130)]
INK = (20, 20, 20)
GRID = (222, 222, 222)
CURVE_FONT = ("Times New Roman", 10)
LABEL_FONT = ("Times New Roman", 11)
UI_FONT = ("Microsoft YaHei UI", 10)
MAX_TABLE_ROWS = 20000
MAX_ANCHORS = 6


def app_dir():
    exe = os.path.basename(sys.executable).lower()
    if exe.startswith("jws"):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def cfg_path():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    folder = os.path.join(base, "JWSReader")
    try:
        os.makedirs(folder, exist_ok=True)
    except Exception:
        return os.path.join(app_dir(), "jws_reader.cfg")
    return os.path.join(folder, "jws_reader.cfg")


def load_cfg():
    try:
        with open(cfg_path(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_cfg(data):
    try:
        with open(cfg_path(), "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)
    except Exception:
        pass


def help_path():
    for name in (os.path.join("docs", "help.txt"), "help.txt",
                 os.path.join("帮助文档", "帮助.txt"), "帮助.txt"):
        path = os.path.join(app_dir(), name)
        if os.path.exists(path):
            return path
    return os.path.join(app_dir(), "docs", "help.txt")


def load_help():
    try:
        with open(help_path(), "r", encoding="utf-8") as fh:
            body = fh.read().strip()
        if body:
            return body
    except Exception:
        pass
    return APP_NAME + "\n\n把 .jws 文件拖进窗口即可载入。\n\n" + AUTHOR


def normalize_drop(paths):
    out = []
    for raw in paths:
        path = os.path.normpath(raw)
        if os.path.isdir(path):
            for name in sorted(os.listdir(path)):
                if name.lower().endswith((".jws", ".jwb")):
                    out.append(os.path.join(path, name))
        elif path.lower().endswith((".jws", ".jwb")):
            out.append(path)
    return out


def load_font(size, bold=False):
    windir = os.environ.get("WINDIR", r"C:\Windows")
    pool = ["timesbd.ttf", "georgiab.ttf", "arialbd.ttf"] if bold else ["times.ttf", "georgia.ttf", "arial.ttf"]
    for item in pool:
        path = os.path.join(windir, "Fonts", item)
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


class DropHook:
    WM_DROPFILES = 0x0233
    GWLP_WNDPROC = -4

    def __init__(self, window, callback):
        self.ok = False
        self.err = None
        self.window = window
        self.callback = callback
        try:
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            shell32 = ctypes.WinDLL("shell32", use_last_error=True)
            self.user32 = user32
            self.shell32 = shell32
            user32.GetParent.restype = wintypes.HWND
            user32.GetParent.argtypes = [wintypes.HWND]
            if ctypes.sizeof(ctypes.c_void_p) == 8:
                setter = user32.SetWindowLongPtrW
            else:
                setter = user32.SetWindowLongW
            caller = user32.CallWindowProcW
            setter.restype = ctypes.c_void_p
            setter.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
            caller.restype = ctypes.c_ssize_t
            caller.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
            shell32.DragQueryFileW.restype = wintypes.UINT
            shell32.DragQueryFileW.argtypes = [wintypes.HANDLE, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT]
            shell32.DragFinish.argtypes = [wintypes.HANDLE]
            shell32.DragAcceptFiles.argtypes = [wintypes.HWND, wintypes.BOOL]
            self.caller = caller
            hwnd = user32.GetParent(wintypes.HWND(window.winfo_id()))
            if not hwnd:
                hwnd = wintypes.HWND(window.winfo_id())
            self.hwnd = hwnd
            proto = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t)
            self.proc = proto(self.dispatch)
            self.old = setter(self.hwnd, self.GWLP_WNDPROC, ctypes.cast(self.proc, ctypes.c_void_p))
            shell32.DragAcceptFiles(self.hwnd, True)
            self.ok = bool(self.old)
        except Exception as exc:
            self.err = exc
            self.ok = False

    def dispatch(self, hwnd, msg, wparam, lparam):
        if msg == self.WM_DROPFILES:
            try:
                total = self.shell32.DragQueryFileW(wparam, 0xFFFFFFFF, None, 0)
                paths = []
                for i in range(total):
                    need = self.shell32.DragQueryFileW(wparam, i, None, 0)
                    buf = ctypes.create_unicode_buffer(need + 1)
                    self.shell32.DragQueryFileW(wparam, i, buf, need + 1)
                    if buf.value:
                        paths.append(buf.value)
                self.shell32.DragFinish(wparam)
                if paths:
                    self.window.after(10, self.callback, paths)
            except Exception:
                pass
            return 0
        return self.caller(self.old, hwnd, msg, wparam, lparam)


class Jws:
    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.warn = []
        self.inst = ""
        self.sn = ""
        with open(path, "rb") as fh:
            raw = fh.read()
        self.size = len(raw)
        if raw[:4] == MAGIC_RAW:
            self.load_raw(raw)
        elif raw[:4] == MAGIC_OLE:
            raise ValueError(
                "这是 OLE 复合文档分支的 .jws，本程序只支持 1.50 裸格式。\n"
                "请用 JASCO SpectraManager 打开后另存为文本，或改用 jws2txt 转换。"
            )
        else:
            raise ValueError("文件头为 %s，不是可识别的 JASCO JWS 文件。" % raw[:4].hex())

    def load_raw(self, raw):
        if len(raw) < HDR_LEN:
            raise ValueError("文件仅 %d 字节，不足 0x740 头部长度，可能已损坏或被截断。" % len(raw))
        self.nch = struct.unpack_from("<H", raw, 0x82)[0]
        self.npts = struct.unpack_from("<i", raw, 0x84)[0]
        self.x0, self.x1, self.dx = struct.unpack_from("<3d", raw, 0x88)
        dsize = struct.unpack_from("<q", raw, 0xC8)[0]
        self.inst = self.read_text(raw, 0x140, 16)
        self.sn = self.read_text(raw, 0x160, 16)
        if self.npts <= 0 or self.nch <= 0:
            raise ValueError("头部声明的点数 %d 或通道数 %d 非法，文件结构已破坏。" % (self.npts, self.nch))
        expect = self.nch * self.npts * 4
        if dsize != expect:
            self.warn.append(
                "头部声明数据区 %d 字节，与 通道%d × 点数%d × 4 = %d 不符，已按文件实际长度回推。"
                % (dsize, self.nch, self.npts, expect)
            )
            self.nch = (len(raw) - HDR_LEN) // (self.npts * 4)
            dsize = self.nch * self.npts * 4
        if self.nch < 1:
            raise ValueError("文件内没有完整的数据通道，可能已被截断。")
        if HDR_LEN + dsize != len(raw):
            self.warn.append(
                "数据区结束于 %d 字节，文件实际 %d 字节，尾部尚有 %d 字节未纳入解析。"
                % (HDR_LEN + dsize, len(raw), len(raw) - HDR_LEN - dsize)
            )
        values = struct.unpack_from("<%df" % (dsize // 4), raw, HDR_LEN)
        self.chans = [list(values[i * self.npts:(i + 1) * self.npts]) for i in range(self.nch)]
        self.desc = []
        for i in range(self.nch):
            off = 0xE0 + 24 * i
            if off + 24 <= HDR_LEN:
                v = struct.unpack_from("<4f", raw, off + 8)
                self.desc.append((v[0], v[1], v[2], v[3]))
            else:
                self.desc.append(None)
        self.lam = [self.x0 + self.dx * i for i in range(self.npts)]
        self.names = [self.channel_name(i) for i in range(self.nch)]

    def channel_name(self, i):
        box = self.desc[i] if i < len(self.desc) else None
        if box:
            low = box[3]
            high = box[1]
            if low < 0:
                return "CD (mdeg)"
            if high > 150:
                return "HT (V)"
            if high <= 10:
                return "Abs"
        return "Channel %d" % (i + 1)

    @staticmethod
    def read_text(raw, off, length):
        try:
            return raw[off:off + length].split(b"\x00")[0].decode("ascii", "ignore").strip()
        except Exception:
            return ""

    def summary(self):
        lines = [
            "文件    %s" % self.name,
            "格式    JWS 1.50 裸格式    仪器 %s    序列号 %s" % (self.inst or "未知", self.sn or "未知"),
            "扫描    %.1f → %.1f nm    步长 %.2f nm    %d 点    %d 通道"
            % (self.x0, self.x1, self.dx, self.npts, self.nch),
        ]
        for name, data in zip(self.names, self.chans):
            lines.append("通道    %-12s 范围 %.4g ~ %.4g" % (name, min(data), max(data)))
        for item in self.warn:
            lines.append("提示    " + item)
        return "\n".join(lines)

    def keep(self, lo, hi):
        low, high = min(lo, hi), max(lo, hi)
        idx = [i for i, w in enumerate(self.lam) if low - 1e-9 <= w <= high + 1e-9]
        if len(idx) < 2:
            idx = list(range(self.npts))
        return idx


def build_panels(count):
    if count == 1:
        return [{"L": [0], "R": []}]
    if count == 2:
        return [{"L": [0], "R": []}, {"L": [1], "R": []}]
    panels = [{"L": [0], "R": []}, {"L": [1], "R": [2]}]
    for i in range(3, count):
        panels.append({"L": [i], "R": []})
    return panels


def nice_ticks(low, high, target=6):
    span = high - low
    if span <= 0:
        return [low], 1.0
    raw = span / float(target)
    mag = 10.0 ** math.floor(math.log10(raw))
    step = mag * 10
    for mul in (1, 2, 2.5, 5, 10):
        if raw <= mul * mag:
            step = mul * mag
            break
    start = math.ceil(low / step) * step
    ticks = []
    value = start
    while value <= high + step * 1e-6:
        ticks.append(round(value, 10))
        value += step
    return ticks, step


def fmt_num(value, step):
    if step >= 1:
        return "%d" % round(value)
    if step >= 0.1:
        return "%.1f" % value
    if step >= 0.01:
        return "%.2f" % value
    return "%.3f" % value


def pad_range(values):
    low = min(values)
    high = max(values)
    if high - low < 1e-9:
        high = low + 1.0
    span = high - low
    return low - span * 0.08, high + span * 0.08


def make_figure(jws, xlo, xhi):
    keep = jws.keep(xlo, xhi)
    panels = build_panels(jws.nch)
    f_lab = load_font(42)
    f_num = load_font(34)
    f_title = load_font(50, True)
    f_lege = load_font(36)
    width = 2720
    left, right = 430, 350
    top = 210
    panel_h = 680
    gap = 280
    bottom = 210
    height = top + len(panels) * panel_h + (len(panels) - 1) * gap + bottom
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    xs = [jws.lam[i] for i in keep]
    xlow, xhigh = min(xs), max(xs)
    if xhigh - xlow < 1e-9:
        xhigh = xlow + 1.0

    def px(value):
        return left + (value - xlow) / (xhigh - xlow) * (width - left - right)

    def rotated(text, cx, cy, font, color=INK):
        box = Image.new("RGBA", (760, 80), (255, 255, 255, 0))
        ImageDraw.Draw(box).text((8, 4), text, font=font, fill=color)
        box = box.rotate(90, expand=True)
        img.paste(box, (int(cx - box.size[0] / 2), int(cy - box.size[1] / 2)), box)

    xstep_ticks, xstep = nice_ticks(xlow, xhigh, 7)
    for index, panel in enumerate(panels):
        y0 = top + index * (panel_h + gap)
        y1 = y0 + panel_h

        left_vals = []
        for s in panel["L"]:
            left_vals += [jws.chans[s][i] for i in keep]
        right_vals = []
        for s in panel["R"]:
            right_vals += [jws.chans[s][i] for i in keep]
        lylo, lyhi = pad_range(left_vals)
        lyticks, lystep = nice_ticks(lylo, lyhi, 6)
        rylo, ryhi = pad_range(right_vals) if right_vals else (0.0, 1.0)
        ryticks, rystep = nice_ticks(rylo, ryhi, 6) if right_vals else ([], 1.0)

        def py_left(v, y0=y0, y1=y1, a=lylo, b=lyhi):
            return y1 - (v - a) / (b - a) * (y1 - y0)

        def py_right(v, y0=y0, y1=y1, a=rylo, b=ryhi):
            return y1 - (v - a) / (b - a) * (y1 - y0)

        draw.rectangle([left, y0, width - right, y1], outline=(0, 0, 0), width=4)
        for tick in lyticks:
            ypos = py_left(tick)
            if y0 <= ypos <= y1:
                draw.line([left, ypos, width - right, ypos], fill=GRID, width=2)
                draw.line([left - 22, ypos, left, ypos], fill=(0, 0, 0), width=4)
                label = fmt_num(tick, lystep)
                draw.text((left - 32 - draw.textlength(label, font=f_num), ypos - 21), label, font=f_num, fill=INK)
        for tick in xstep_ticks:
            xpos = px(tick)
            draw.line([xpos, y0, xpos, y1], fill=GRID, width=2)
        for tick in ryticks:
            ypos = py_right(tick)
            if y0 <= ypos <= y1:
                draw.line([width - right, ypos, width - right + 22, ypos], fill=(0, 0, 0), width=4)
                label = fmt_num(tick, rystep)
                draw.text((width - right + 32, ypos - 21), label, font=f_num, fill=INK)
        for tick in xstep_ticks:
            xpos = px(tick)
            if left <= xpos <= width - right:
                draw.line([xpos, y1, xpos, y1 + 22], fill=(0, 0, 0), width=4)
                label = fmt_num(tick, xstep)
                draw.text((xpos - draw.textlength(label, font=f_num) / 2, y1 + 32), label, font=f_num, fill=INK)

        draw.text((left - 14, y0 - 96), "(%s)" % chr(97 + index), font=f_title, fill=INK)
        rotated(jws.names[panel["L"][0]], left - 215, (y0 + y1) / 2, f_lab)
        if right_vals:
            rotated(jws.names[panel["R"][0]], width - right + 165, (y0 + y1) / 2, f_lab)
        if index == len(panels) - 1:
            text = "Wavelength (nm)"
            draw.text(((left + width - right) / 2 - draw.textlength(text, font=f_lab) / 2, y1 + 100), text, font=f_lab, fill=INK)

        for s in panel["L"]:
            color = RGB[s % len(RGB)]
            pts = [(px(jws.lam[i]), py_left(jws.chans[s][i])) for i in keep]
            draw.line(pts, fill=color, width=6, joint="curve")
        for s in panel["R"]:
            color = RGB[s % len(RGB)]
            pts = [(px(jws.lam[i]), py_right(jws.chans[s][i])) for i in keep]
            draw.line(pts, fill=color, width=6, joint="curve")

        series = panel["L"] + panel["R"]
        if len(series) > 1:
            band = int((y1 - y0) * 0.32)
            zone_l = zone_r = 0
            for s in series:
                mapper = py_left if s in panel["L"] else py_right
                for i in keep:
                    ypos = mapper(jws.chans[s][i])
                    if y0 <= ypos <= y0 + band:
                        if px(jws.lam[i]) < left + (width - right - left) * 0.42:
                            zone_l += 1
                        else:
                            zone_r += 1
            box_w, box_h = 300, 78 * len(series) + 24
            bx = left + 40 if zone_l <= zone_r else width - right - box_w - 40
            by = y0 + 30
            draw.rectangle([bx, by, bx + box_w, by + box_h], fill=(255, 255, 255), outline=(120, 120, 120), width=3)
            for k, s in enumerate(series):
                color = RGB[s % len(RGB)]
                ty = by + 24 + k * 78
                draw.line([bx + 22, ty + 22, bx + 92, ty + 22], fill=color, width=6)
                draw.text((bx + 112, ty), jws.names[s], font=f_lege, fill=color)
    return img


def export_csv(jws, path, cutoff):
    keep = jws.keep(cutoff, max(jws.lam))
    lines = ["\t".join(["Wavelength (nm)"] + jws.names)]
    for i in keep:
        row = ["%.2f" % jws.lam[i]]
        for data in jws.chans:
            row.append("%.5g" % data[i])
        lines.append("\t".join(row))
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        fh.write("\n".join(lines) + "\n")


def export_xlsx(jws, path, cutoff):
    keep = jws.keep(cutoff, max(jws.lam))
    book = Workbook()
    sheet = book.active
    sheet.title = "data"
    sheet.append(["Wavelength (nm)"] + jws.names)
    for cell in sheet[1]:
        cell.font = XLFont(name="Times New Roman", bold=True, size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for i in keep:
        sheet.append([round(jws.lam[i], 2)] + [round(data[i], 5) for data in jws.chans])
    for col in range(1, len(jws.names) + 2):
        letter = chr(64 + col) if col <= 26 else "A" + chr(64 + col - 26)
        sheet.column_dimensions[letter].width = 16 if col == 1 else 15
    for row in sheet.iter_rows(min_row=2, max_row=sheet.max_row):
        for cell in row:
            cell.font = XLFont(name="Times New Roman", size=10)
            cell.number_format = "0.00" if cell.column == 1 else "0.00000"
    sheet.freeze_panes = "A2"
    book.save(path)


class ChartPanel(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg="gray92")
        self.app = app
        self.jws = None
        self.lo = 200.0
        self.hi = 270.0
        self.anchors = []
        self.hover = None
        self.press = None
        self.moved = False
        self.layout = []
        bar = tk.Frame(self, bg="gray92")
        bar.pack(side="top", fill="x")
        tk.Label(bar, text="拖动平移 · 滚轮缩放 · 单击锚定数据点 · 右键清除 · 双击复位",
                 font=UI_FONT, fg="gray35", bg="gray92").pack(side="left", padx=(2, 0))
        ttk.Button(bar, text="复位视图", command=lambda: self.reset()).pack(side="right", padx=(6, 0))
        ttk.Button(bar, text="清除锚点", command=self.clear_anchors).pack(side="right")
        self.canvas = tk.Canvas(self, bg="white", highlightthickness=1, highlightbackground="gray60")
        self.canvas.pack(side="top", fill="both", expand=True, pady=(4, 0))
        self.canvas.bind("<Configure>", lambda e: self.redraw())
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", lambda e: self.clear_anchors())
        self.canvas.bind("<Double-Button-1>", lambda e: self.reset())
        self.canvas.bind("<MouseWheel>", self.on_wheel)

    def set_data(self, jws, cutoff):
        self.jws = jws
        self.anchors = []
        self.hover = None
        if jws is None:
            self.redraw()
            return
        self.reset(cutoff)

    def reset(self, cutoff=None):
        if self.jws is None:
            return
        low = min(self.jws.lam)
        high = max(self.jws.lam)
        start = self.app.cutoff() if cutoff is None else cutoff
        self.lo = max(low, min(start, high - 1e-6))
        self.hi = high
        self.anchors = []
        self.redraw()

    def clear_anchors(self):
        self.anchors = []
        self.redraw()

    def on_wheel(self, event):
        if self.jws is None:
            return
        span = self.hi - self.lo
        factor = 0.85 if event.delta > 0 else 1.0 / 0.85
        frac = self.frac_at(event.x)
        if frac is None:
            frac = 0.5
        new_span = min(max(span * factor, 0.5), max(self.jws.lam) - min(self.jws.lam))
        center = self.lo + span * frac
        self.lo = center - new_span * frac
        self.hi = center + new_span * (1 - frac)
        self.clamp()
        self.redraw()

    def clamp(self):
        low = min(self.jws.lam)
        high = max(self.jws.lam)
        span = self.hi - self.lo
        if span >= high - low:
            self.lo, self.hi = low, high
            return
        if self.lo < low:
            self.lo, self.hi = low, low + span
        if self.hi > high:
            self.lo, self.hi = high - span, high

    def frac_at(self, x):
        if not self.layout:
            return None
        left, right = self.layout[0]["left"], self.layout[0]["right"]
        if x < left or x > right or right <= left:
            return None
        return (x - left) / float(right - left)

    def x_at(self, x):
        frac = self.frac_at(x)
        if frac is None:
            return None
        return self.lo + frac * (self.hi - self.lo)

    def nearest(self, wavelength):
        if self.jws is None:
            return None
        best = None
        gap = None
        for i, w in enumerate(self.jws.lam):
            d = abs(w - wavelength)
            if gap is None or d < gap:
                gap = d
                best = i
        return best

    def on_press(self, event):
        self.press = (event.x, event.y)
        self.moved = False

    def on_drag(self, event):
        if self.jws is None or self.press is None or not self.layout:
            return
        dx = event.x - self.press[0]
        if abs(dx) > 3 or abs(event.y - self.press[1]) > 3:
            self.moved = True
        if not self.moved:
            return
        left = self.layout[0]["left"]
        right = self.layout[0]["right"]
        if right <= left:
            return
        span = self.hi - self.lo
        shift = -dx / float(right - left) * span
        self.lo += shift
        self.hi += shift
        self.clamp()
        self.press = (event.x, event.y)
        self.redraw()

    def on_release(self, event):
        if self.jws is None:
            self.press = None
            return
        if not self.moved:
            wavelength = self.x_at(event.x)
            if wavelength is not None:
                index = self.nearest(wavelength)
                if index is not None:
                    if index in self.anchors:
                        self.anchors.remove(index)
                    else:
                        self.anchors.append(index)
                        if len(self.anchors) > MAX_ANCHORS:
                            self.anchors.pop(0)
                    self.redraw()
        self.press = None
        self.moved = False

    def on_motion(self, event):
        if self.jws is None:
            return
        wavelength = self.x_at(event.x)
        if wavelength is None:
            self.on_leave(event)
            return
        index = self.nearest(wavelength)
        if index != self.hover:
            self.hover = index
            self.redraw()

    def on_leave(self, event=None):
        if self.hover is not None:
            self.hover = None
            self.redraw()

    def redraw(self):
        self.canvas.delete("all")
        self.layout = []
        width = max(self.canvas.winfo_width(), 200)
        height = max(self.canvas.winfo_height(), 200)
        if self.jws is None:
            self.canvas.create_text(width / 2, height / 2,
                                    text="当前没有载入文件\n把 .jws 文件拖进窗口，或点击「打开文件」",
                                    font=("Microsoft YaHei UI", 12), fill="gray45", justify="center")
            return
        panels = build_panels(self.jws.nch)
        left = 92
        right = width - 76
        top = 26
        bottom = height - 62
        if right - left < 120 or bottom - top < 120:
            return
        gap = 44
        panel_h = (bottom - top - gap * (len(panels) - 1)) / float(len(panels))
        keep = self.jws.keep(self.lo, self.hi)

        def xmap(value):
            return left + (value - self.lo) / (self.hi - self.lo) * (right - left)

        xticks, xstep = nice_ticks(self.lo, self.hi, 7)
        for index, panel in enumerate(panels):
            y0 = top + index * (panel_h + gap)
            y1 = y0 + panel_h
            left_vals = []
            for s in panel["L"]:
                left_vals += [self.jws.chans[s][i] for i in keep]
            right_vals = []
            for s in panel["R"]:
                right_vals += [self.jws.chans[s][i] for i in keep]
            lylo, lyhi = pad_range(left_vals)
            lyticks, lystep = nice_ticks(lylo, lyhi, 6)
            has_right = bool(right_vals)
            if has_right:
                rylo, ryhi = pad_range(right_vals)
                ryticks, rystep = nice_ticks(rylo, ryhi, 6)
            else:
                rylo, ryhi, ryticks, rystep = 0.0, 1.0, [], 1.0

            def yl(value, y0=y0, y1=y1, a=lylo, b=lyhi):
                return y1 - (value - a) / (b - a) * (y1 - y0)

            def yr(value, y0=y0, y1=y1, a=rylo, b=ryhi):
                return y1 - (value - a) / (b - a) * (y1 - y0)

            self.canvas.create_rectangle(left, y0, right, y1, outline="black", width=1)
            for tick in lyticks:
                yy = yl(tick)
                if y0 <= yy <= y1:
                    self.canvas.create_line(left, yy, right, yy, fill="gray88")
                    self.canvas.create_line(left - 5, yy, left, yy, fill="black")
                    self.canvas.create_text(left - 8, yy, text=fmt_num(tick, lystep), anchor="e",
                                            font=CURVE_FONT, fill="black")
            for tick in xticks:
                xx = xmap(tick)
                if left <= xx <= right:
                    self.canvas.create_line(xx, y0, xx, y1, fill="gray88")
                    self.canvas.create_line(xx, y1, xx, y1 + 5, fill="black")
                    self.canvas.create_text(xx, y1 + 8, text=fmt_num(tick, xstep), anchor="n",
                                            font=CURVE_FONT, fill="black")
            if has_right:
                for tick in ryticks:
                    yy = yr(tick)
                    if y0 <= yy <= y1:
                        self.canvas.create_line(right, yy, right + 5, yy, fill="black")
                        self.canvas.create_text(right + 8, yy, text=fmt_num(tick, rystep), anchor="w",
                                                font=CURVE_FONT, fill="black")
            mark = self.canvas.create_text(left + 28, y0 - 5, text="(%s)" % chr(97 + index), anchor="sw",
                                           font=("Times New Roman", 11, "bold"), fill="black")
            self.canvas.create_text(22, (y0 + y1) / 2, text=self.jws.names[panel["L"][0]], angle=90,
                                    font=LABEL_FONT, fill="black")
            if has_right:
                self.canvas.create_text(width - 20, (y0 + y1) / 2, text=self.jws.names[panel["R"][0]],
                                        angle=90, font=LABEL_FONT, fill="black")
            for s in panel["L"]:
                coords = []
                for i in keep:
                    coords += [xmap(self.jws.lam[i]), yl(self.jws.chans[s][i])]
                if len(coords) >= 4:
                    self.canvas.create_line(coords, fill=COLORS[s % len(COLORS)], width=2)
            for s in panel["R"]:
                coords = []
                for i in keep:
                    coords += [xmap(self.jws.lam[i]), yr(self.jws.chans[s][i])]
                if len(coords) >= 4:
                    self.canvas.create_line(coords, fill=COLORS[s % len(COLORS)], width=2)
            series = panel["L"] + panel["R"]
            if len(series) > 1:
                bx = right - 150
                by = y0 + 10
                for k, s in enumerate(series):
                    ty = by + k * 18
                    self.canvas.create_line(bx, ty + 7, bx + 26, ty + 7, fill=COLORS[s % len(COLORS)], width=3)
                    self.canvas.create_text(bx + 32, ty, text=self.jws.names[s], anchor="nw",
                                            font=CURVE_FONT, fill=COLORS[s % len(COLORS)])
            self.layout.append({"left": left, "right": right, "top": y0, "bottom": y1,
                                "yl": yl, "yr": yr, "panel": panel})
        self.canvas.create_text((left + right) / 2, height - 16, text="Wavelength (nm)",
                                font=LABEL_FONT, fill="black")
        for index in self.anchors:
            self.draw_marker(index, True)
        if self.hover is not None and self.hover not in self.anchors:
            self.draw_marker(self.hover, False)

    def draw_marker(self, index, anchored):
        if not self.layout:
            return
        left = self.layout[0]["left"]
        right = self.layout[0]["right"]
        wavelength = self.jws.lam[index]
        xx = left + (wavelength - self.lo) / (self.hi - self.lo) * (right - left)
        if xx < left - 1 or xx > right + 1:
            return
        color = "darkorange" if anchored else "gray45"
        dash = (4, 3) if anchored else (2, 4)
        for box in self.layout:
            self.canvas.create_line(xx, box["top"], xx, box["bottom"], fill=color, dash=dash)
        lines = ["λ = %.1f nm" % wavelength]
        for s in range(self.jws.nch):
            lines.append("%s = %.4g" % (self.jws.names[s], self.jws.chans[s][index]))
        anchor_x = min(xx + 12, right - 170)
        label = self.canvas.create_text(anchor_x, self.layout[0]["top"] + 8, text="\n".join(lines),
                                        anchor="nw", font=CURVE_FONT, fill="black")
        area = self.canvas.bbox(label)
        if area:
            frame = self.canvas.create_rectangle(area[0] - 6, area[1] - 4, area[2] + 6, area[3] + 4,
                                                 fill="white", outline=color)
            self.canvas.tag_lower(frame, label)
        if anchored:
            for box in self.layout:
                first = box["panel"]["L"][0]
                yy = box["yl"](self.jws.chans[first][index])
                if box["top"] <= yy <= box["bottom"]:
                    self.canvas.create_oval(xx - 3, yy - 3, xx + 3, yy + 3, fill="darkorange", outline="")

    def export_image(self):
        if self.jws is None:
            return None
        return make_figure(self.jws, self.lo, self.hi)


class TablePanel(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="gray92")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(self, show="headings", selectmode="browse")
        self.tree.grid(row=0, column=0, sticky="nsew")
        ys = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        ys.grid(row=0, column=1, sticky="ns")
        xs = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        xs.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)

    def set_data(self, jws, cutoff):
        self.tree.delete(*self.tree.get_children())
        if jws is None:
            self.tree.configure(columns=())
            return
        names = ["Wavelength (nm)"] + list(jws.names)
        self.tree.configure(columns=names)
        for name in names:
            self.tree.heading(name, text=name)
            self.tree.column(name, width=150 if name == names[0] else 140, anchor="e", stretch=True)
        keep = jws.keep(cutoff, max(jws.lam))
        shown = keep[:MAX_TABLE_ROWS]
        rows = []
        for i in shown:
            rows.append(["%.2f" % jws.lam[i]] + ["%.5g" % data[i] for data in jws.chans])
        if len(keep) > len(shown):
            rows.append(["…"] * len(names))
        for row in rows:
            self.tree.insert("", "end", values=row)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        try:
            style = ttk.Style(self)
            style.configure(".", font=UI_FONT)
            style.configure("Treeview", rowheight=24, font=CURVE_FONT)
            style.configure("Treeview.Heading", font=UI_FONT)
        except Exception:
            pass
        self.title(APP_NAME)
        self.geometry("1620x1000")
        self.minsize(1150, 760)
        self.configure(bg="gray92")
        self.files = []
        self.cache = {}
        self.current = None
        self.drop = None
        self.build_ui()
        self.hook_drop()
        self.bind("<Control-o>", lambda e: self.on_open_files())
        self.bind("<F5>", lambda e: self.on_redraw())
        self.bind("<Escape>", lambda e: self.close_top())
        self.after(120, self.startup_load)

    def build_ui(self):
        bar = tk.Frame(self, bg="gray92")
        bar.pack(side="top", fill="x", padx=12, pady=(10, 4))
        buttons = [
            ("打开文件", self.on_open_files, 8),
            ("打开文件夹", self.on_open_folder, 8),
            ("导出图片 PNG", self.on_export_png, 8),
            ("导出 CSV", self.on_export_csv, 8),
            ("导出 Excel", self.on_export_excel, 8),
            ("批量导出 CSV", self.on_batch_csv, 8),
            ("帮助", self.on_help, 8),
        ]
        for text, command, pad in buttons:
            ttk.Button(bar, text=text, command=command).pack(side="left", padx=(0, pad))
        ttk.Label(bar, text="  最短波长 (nm)").pack(side="left")
        self.var_cut = tk.StringVar(value="200")
        spin = ttk.Spinbox(bar, from_=150, to=1000, increment=1, width=7, textvariable=self.var_cut, command=self.on_redraw)
        spin.pack(side="left", padx=(6, 6))
        spin.bind("<Return>", lambda e: self.on_redraw())
        ttk.Button(bar, text="重绘", command=self.on_redraw).pack(side="left")

        body = tk.Frame(self, bg="gray92")
        body.pack(side="top", fill="both", expand=True, padx=12, pady=6)
        body.columnconfigure(0, weight=0, minsize=300)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        side = tk.Frame(body, bg="gray92")
        side.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        side.rowconfigure(1, weight=1)
        side.columnconfigure(0, weight=1)
        ttk.Label(side, text="文件列表（可把 .jws 拖进窗口）").grid(row=0, column=0, sticky="w", pady=(0, 4))
        holder = tk.Frame(side, bg="gray92")
        holder.grid(row=1, column=0, sticky="nsew")
        holder.rowconfigure(0, weight=1)
        holder.columnconfigure(0, weight=1)
        self.listbox = tk.Listbox(holder, activestyle="dotbox", exportselection=False,
                                  font=UI_FONT, bd=1, relief="solid")
        self.listbox.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.listbox.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.bind("<<ListboxSelect>>", self.on_pick)

        right = tk.Frame(body, bg="gray92")
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        self.book = ttk.Notebook(right)
        self.book.grid(row=0, column=0, sticky="nsew")
        self.chart = ChartPanel(self.book, self)
        self.table = TablePanel(self.book)
        self.book.add(self.chart, text="  图表预览  ")
        self.book.add(self.table, text="  数据表预览  ")

        lower = tk.Frame(self, bg="gray92")
        lower.pack(side="bottom", fill="x", padx=12, pady=(4, 10))
        self.status = tk.Text(lower, height=6, wrap="none", bd=1, relief="solid",
                              font=("Microsoft YaHei UI", 9), bg="gray97", width=60)
        tk.Label(lower, text=AUTHOR, font=("Microsoft YaHei UI", 9), fg="gray35",
                 bg="gray92", anchor="se").pack(side="right", padx=(10, 2))
        self.status.pack(side="left", fill="both", expand=True)
        self.set_status("把 .jws 文件拖进窗口即可载入；也可以点「打开文件」或「打开文件夹」。")

    def hook_drop(self):
        self.drop = DropHook(self, self.handle_drop)
        if not self.drop.ok:
            self.set_status("拖拽功能初始化失败，可将文件拖到程序图标上打开，或使用「打开文件」。")

    def handle_drop(self, paths):
        found = normalize_drop(paths)
        if not found:
            messagebox.showinfo("提示", "拖入的内容里没有 .jws 或 .jwb 文件。")
            return
        self.add_files(found)

    def startup_load(self):
        args = [a for a in sys.argv[1:] if os.path.exists(a)]
        if args:
            self.handle_drop(args)

    def close_top(self):
        target = self.focus_get()
        if isinstance(target, tk.Toplevel):
            target.destroy()

    def set_status(self, text):
        self.status.configure(state="normal")
        self.status.delete("1.0", "end")
        self.status.insert("1.0", text)
        self.status.configure(state="disabled")

    def on_help(self):
        win = tk.Toplevel(self)
        win.title("帮助 — " + APP_NAME)
        win.geometry("880x780")
        win.configure(bg="gray92")
        win.transient(self)
        frame = tk.Frame(win, bg="gray92")
        frame.pack(fill="both", expand=True, padx=14, pady=12)
        text = tk.Text(frame, wrap="char", font=UI_FONT, bg="white",
                       bd=1, relief="solid", padx=14, pady=12)
        text.pack(fill="both", expand=True)
        text.insert("1.0", load_help())
        text.configure(state="disabled")
        ttk.Button(win, text="关闭", command=win.destroy).pack(pady=(0, 12))
        win.focus_set()

    def on_open_files(self):
        init = load_cfg().get("last_dir") or app_dir()
        paths = filedialog.askopenfilenames(title="选择 JWS 文件", initialdir=init,
                                            filetypes=[("JASCO 数据", "*.jws *.jwb"), ("所有文件", "*.*")])
        if paths:
            self.add_files(list(paths))

    def on_open_folder(self):
        init = load_cfg().get("last_dir") or app_dir()
        folder = filedialog.askdirectory(title="选择包含 .jws 的文件夹", initialdir=init)
        if not folder:
            return
        found = [os.path.join(folder, f) for f in sorted(os.listdir(folder))
                 if f.lower().endswith((".jws", ".jwb"))]
        if not found:
            messagebox.showinfo("提示", "该文件夹内没有 .jws 或 .jwb 文件。")
            return
        self.add_files(found)

    def add_files(self, paths):
        keys = set(os.path.normcase(os.path.normpath(p)) for p in self.files)
        first = None
        for raw in paths:
            path = os.path.normpath(raw)
            key = os.path.normcase(path)
            if key in keys:
                continue
            keys.add(key)
            self.files.append(path)
            self.listbox.insert("end", os.path.basename(path))
            if first is None:
                first = path
        if first is None:
            first = os.path.normpath(paths[0])
        index = self.files.index(first)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(index)
        self.listbox.see(index)
        cfg = load_cfg()
        cfg["last_dir"] = os.path.dirname(os.path.abspath(first))
        save_cfg(cfg)
        self.load_path(first, index)

    def on_pick(self, event=None):
        picked = self.listbox.curselection()
        if not picked:
            return
        self.load_path(self.files[picked[0]], picked[0])

    def get_jws(self, path):
        if path not in self.cache:
            self.cache[path] = Jws(path)
        return self.cache[path]

    def load_path(self, path, index):
        try:
            jws = self.get_jws(path)
        except Exception as exc:
            self.current = None
            self.chart.set_data(None, 200)
            self.table.set_data(None, 200)
            self.set_status("无法解析 %s\n%s" % (os.path.basename(path), exc))
            return False
        self.current = jws
        self.var_cut.set("%.0f" % max(150.0, jws.x1))
        self.set_status(jws.summary())
        self.on_redraw()
        return True

    def cutoff(self):
        try:
            return float(self.var_cut.get())
        except Exception:
            return 150.0

    def on_redraw(self):
        if self.current is None:
            self.chart.set_data(None, 200)
            self.table.set_data(None, 200)
            return
        cut = self.cutoff()
        self.chart.set_data(self.current, cut)
        self.table.set_data(self.current, cut)

    def need_current(self):
        if self.current is None:
            messagebox.showinfo("提示", "请先载入一个文件。")
            return False
        return True

    def on_export_png(self):
        if not self.need_current():
            return
        default = os.path.splitext(self.current.name)[0] + "_谱图.png"
        path = filedialog.asksaveasfilename(title="保存图片", defaultextension=".png",
                                            initialfile=default, filetypes=[("PNG 图片", "*.png")])
        if not path:
            return
        try:
            image = self.chart.export_image()
            image.save(path, dpi=(DPI, DPI))
            messagebox.showinfo("完成", "图片已保存（按当前视图范围）：\n" + path)
        except Exception as exc:
            messagebox.showerror("保存失败", str(exc))

    def on_export_csv(self):
        if not self.need_current():
            return
        default = os.path.splitext(self.current.name)[0] + ".txt"
        path = filedialog.asksaveasfilename(title="保存 CSV", defaultextension=".txt",
                                            initialfile=default, filetypes=[("制表符文本", "*.txt *.csv"), ("所有文件", "*.*")])
        if not path:
            return
        try:
            export_csv(self.current, path, self.cutoff())
            messagebox.showinfo("完成", "数据已保存：\n" + path)
        except Exception as exc:
            messagebox.showerror("保存失败", str(exc))

    def on_export_excel(self):
        if not self.need_current():
            return
        default = os.path.splitext(self.current.name)[0] + ".xlsx"
        path = filedialog.asksaveasfilename(title="保存 Excel", defaultextension=".xlsx",
                                            initialfile=default, filetypes=[("Excel 工作簿", "*.xlsx")])
        if not path:
            return
        try:
            export_xlsx(self.current, path, self.cutoff())
            messagebox.showinfo("完成", "数据已保存：\n" + path)
        except Exception as exc:
            messagebox.showerror("保存失败", str(exc))

    def on_batch_csv(self):
        if not self.files:
            messagebox.showinfo("提示", "文件列表为空。")
            return
        folder = filedialog.askdirectory(title="选择输出文件夹")
        if not folder:
            return
        done = 0
        fails = []
        for path in self.files:
            try:
                jws = self.get_jws(path)
                out = os.path.join(folder, os.path.splitext(jws.name)[0] + ".txt")
                export_csv(jws, out, min(jws.lam))
                done += 1
            except Exception as exc:
                fails.append("%s : %s" % (os.path.basename(path), exc))
        text = "已导出 %d 个文件到：\n%s" % (done, folder)
        if fails:
            text += "\n\n失败 %d 个：\n%s" % (len(fails), "\n".join(fails))
        self.set_status(text)
        messagebox.showinfo("批量导出", text)


def main():
    if len(sys.argv) >= 6 and sys.argv[1] == "--render":
        jws = Jws(sys.argv[2])
        make_figure(jws, float(sys.argv[3]), float(sys.argv[4])).save(sys.argv[5], dpi=(DPI, DPI))
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
