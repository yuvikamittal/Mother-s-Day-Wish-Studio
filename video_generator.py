"""
Mother's Day Video Maker 🌸
Run: python mothers_day_video_maker.py
Requirements: pip install pillow imageio
"""

import os
import math
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont

# ── Try optional export library ──────────────────────────────────────────────
try:
    import imageio
    HAS_IMAGEIO = True
except ImportError:
    HAS_IMAGEIO = False

# ── Colour palette ────────────────────────────────────────────────────────────
PINK_DARK   = "#c9748f"
PINK_MID    = "#e8a4b8"
PINK_LIGHT  = "#f7d6e0"
PINK_PALE   = "#fdf0f4"
CREAM       = "#fff8f0"
BROWN_SOFT  = "#8b6f6f"
WHITE       = "#ffffff"
TEXT_DARK   = "#5c3d3d"
TEXT_MID    = "#9e7070"
GREEN_SOFT  = "#b5c9a8"


# ─────────────────────────────────────────────────────────────────────────────
class VideoMaker:
    # ── Slideshow state ──────────────────────────────────────────────────────
    TRANS_MS   = 800     # transition duration in ms
    TRANS_STEPS = 20     # frames per transition

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Mother's Day Video Maker 🌸")
        self.root.geometry("1530x790+0+0")
        self.root.config(bg=PINK_PALE)
        self.root.resizable(True, True)
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        # Photo store
        self.photos: list[Image.Image] = []
        self.photo_paths: list[str] = []
        self.thumb_widgets: list[tuple] = []

        # Settings vars (created before build_ui so widgets can bind to them)
        self.layout_var   = tk.StringVar(value="mixed")
        self.caption_var  = tk.StringVar(value="Happy Mother's Day 🌸")
        self.cap_pos_var  = tk.StringVar(value="bottom")
        self.trans_var    = tk.StringVar(value="fade")
        self.kenburns_var = tk.BooleanVar(value=True)

        # Playback state
        self._playing      = False
        self._slide_idx    = 0
        self._after_id     = None
        self._trans_step   = 0
        self._in_transition = False
        self._frames: list[Image.Image] = []   # rendered PIL frames for export
        self._tk_frame: ImageTk.PhotoImage | None = None

        self._build_ui()

    # ══════════════════════════════════════════════════════════════════════════
    #  UI
    # ══════════════════════════════════════════════════════════════════════════
    def _build_ui(self):
        # ── Header ────────────────────────────────────────────────────────────
        hdr = tk.Frame(self.root, bg=PINK_MID)
        hdr.pack(fill=tk.X)
        tk.Frame(self.root, bg=PINK_LIGHT, height=3).pack(fill=tk.X)

        inner_h = tk.Frame(hdr, bg=PINK_MID)
        inner_h.pack(pady=10)
        tk.Label(inner_h, text="🌸  Mother's Day Video Maker  🌸",
                 font=("Georgia", 22, "bold italic"),
                 bg=PINK_MID, fg=WHITE).pack()
        tk.Label(inner_h, text="craft a beautiful slideshow for her",
                 font=("Georgia", 10, "italic"),
                 bg=PINK_MID, fg=PINK_PALE).pack()
        tk.Frame(self.root, bg=PINK_LIGHT, height=3).pack(fill=tk.X)

        # ── Body ──────────────────────────────────────────────────────────────
        body = tk.Frame(self.root, bg=PINK_PALE)
        body.pack(fill=tk.BOTH, expand=True, padx=14, pady=10)

        self._build_left(body)
        self._build_mid(body)
        self._build_right(body)

        # ── Status bar ────────────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Ready  ·  Add photos to begin")
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Georgia", 9, "italic"),
                 bg=PINK_LIGHT, fg=BROWN_SOFT,
                 anchor=tk.W, padx=14, pady=4).pack(fill=tk.X, side=tk.BOTTOM)

    # ── Left panel: photos ────────────────────────────────────────────────────
    def _build_left(self, parent):
        left = tk.Frame(parent, bg=WHITE, bd=0, width=240,
                        highlightthickness=1, highlightbackground=PINK_LIGHT)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)

        tk.Label(left, text="Your Photos", font=("Georgia", 13, "bold"),
                 bg=WHITE, fg=TEXT_DARK).pack(pady=(14, 4))
        tk.Label(left, text="select one or many at once",
                 font=("Georgia", 9, "italic"),
                 bg=WHITE, fg=TEXT_MID).pack(pady=(0, 8))
        tk.Frame(left, bg=PINK_LIGHT, height=1).pack(fill=tk.X, padx=14)

        self._sbtn(left, "+ Add Photos",   PINK_DARK,  self.add_photos,  pady=8)
        self._sbtn(left, "✕  Remove Last", PINK_MID,   self.remove_last)
        self._sbtn(left, "🗑  Clear All",   BROWN_SOFT, self.clear_all)
        tk.Frame(left, bg=PINK_LIGHT, height=1).pack(fill=tk.X, padx=14, pady=6)

        list_outer = tk.Frame(left, bg=WHITE)
        list_outer.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.thumb_canvas = tk.Canvas(list_outer, bg=PINK_PALE,
                                      highlightthickness=0, bd=0)
        sb = tk.Scrollbar(list_outer, orient=tk.VERTICAL,
                          command=self.thumb_canvas.yview)
        self.thumb_canvas.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.thumb_canvas.pack(fill=tk.BOTH, expand=True)

        self.thumb_inner = tk.Frame(self.thumb_canvas, bg=PINK_PALE)
        self.thumb_canvas.create_window((0, 0), window=self.thumb_inner, anchor=tk.NW)
        self.thumb_inner.bind("<Configure>", lambda e:
            self.thumb_canvas.configure(scrollregion=self.thumb_canvas.bbox("all")))

        self.count_lbl = tk.Label(left, text="0 photos",
                                  font=("Georgia", 9, "italic"),
                                  bg=WHITE, fg=PINK_DARK)
        self.count_lbl.pack(pady=8)

    # ── Middle panel: settings ─────────────────────────────────────────────────
    def _build_mid(self, parent):
        mid = tk.Frame(parent, bg=WHITE, width=270,
                       highlightthickness=1, highlightbackground=PINK_LIGHT)
        mid.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        mid.pack_propagate(False)

        mid_outer = tk.Frame(mid, bg=WHITE)
        mid_outer.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.mid_canvas = tk.Canvas(mid_outer, bg=PINK_PALE,
                                    highlightthickness=0, bd=0)
        sb_mid = tk.Scrollbar(mid_outer, orient=tk.VERTICAL,
                              command=self.mid_canvas.yview)
        self.mid_canvas.configure(yscrollcommand=sb_mid.set)
        sb_mid.pack(side=tk.RIGHT, fill=tk.Y)
        self.mid_canvas.pack(fill=tk.BOTH, expand=True)

        f = tk.Frame(self.mid_canvas, bg=PINK_PALE)
        self.mid_canvas.create_window((0, 0), window=f, anchor=tk.NW)
        f.bind("<Configure>", lambda e:
               self.mid_canvas.configure(scrollregion=self.mid_canvas.bbox("all")))

        def sec(t):
            tk.Label(f, text=t, font=("Georgia", 9, "bold"),
                     bg=WHITE, fg=PINK_DARK).pack(pady=(10, 0), anchor=tk.W, padx=16)

        def sldr(attr, default, lo, hi, label):
            tk.Label(f, text=label, font=("Georgia", 8),
                     bg=WHITE, fg=TEXT_MID).pack(anchor=tk.W, padx=16)
            var = tk.IntVar(value=default)
            setattr(self, attr, var)
            row = tk.Frame(f, bg=WHITE)
            row.pack(fill=tk.X, padx=16)
            tk.Scale(row, from_=lo, to=hi, orient=tk.HORIZONTAL, variable=var,
                     bg=WHITE, fg=TEXT_DARK, troughcolor=PINK_LIGHT,
                     highlightthickness=0, length=170,
                     showvalue=True, font=("Georgia", 8)).pack(side=tk.LEFT)

        sec("Canvas Size")
        sldr("width_var",  1280, 480,  1920, "Width")
        sldr("height_var",  720, 360,  1080, "Height")

        sec("Slide Duration (seconds)")
        sldr("dur_var", 3, 1, 10, "Seconds per slide")

        sec("Transition")
        for lbl, val in [("Fade", "fade"), ("Slide Left", "slide"),
                         ("Zoom In", "zoom"), ("Heart Wipe ❤", "heart")]:
            tk.Radiobutton(f, text=lbl, variable=self.trans_var, value=val,
                           font=("Georgia", 9), bg=WHITE, fg=TEXT_DARK,
                           selectcolor=PINK_LIGHT, activebackground=WHITE,
                           cursor="hand2").pack(anchor=tk.W, padx=20)

        sec("Caption")
        tk.Entry(f, textvariable=self.caption_var, font=("Georgia", 9),
                 bg=PINK_PALE, fg=TEXT_DARK, relief=tk.FLAT, bd=0,
                 highlightthickness=1, highlightbackground=PINK_MID
                 ).pack(fill=tk.X, padx=16, ipady=4)

        sec("Caption Position")
        for lbl, val in [("Top", "top"), ("Middle", "mid"), ("Bottom", "bottom")]:
            tk.Radiobutton(f, text=lbl, variable=self.cap_pos_var, value=val,
                           font=("Georgia", 9), bg=WHITE, fg=TEXT_DARK,
                           selectcolor=PINK_LIGHT, activebackground=WHITE,
                           cursor="hand2").pack(anchor=tk.W, padx=20)

        sec("Ken Burns Effect")
        tk.Checkbutton(f, text="Slow zoom on each slide",
                       variable=self.kenburns_var,
                       font=("Georgia", 9), bg=WHITE, fg=TEXT_DARK,
                       selectcolor=PINK_LIGHT, activebackground=WHITE,
                       cursor="hand2").pack(anchor=tk.W, padx=20)

        tk.Frame(f, bg=PINK_LIGHT, height=1).pack(fill=tk.X, padx=14, pady=10)

        self._sbtn(f, "▶  Play Preview",    PINK_DARK,  self.play_preview,  pady=8)
        self._sbtn(f, "⏸  Pause",           PINK_MID,   self.pause_preview)
        self._sbtn(f, "⏮  Restart",         BROWN_SOFT, self.restart_preview)
        tk.Frame(f, bg=PINK_LIGHT, height=1).pack(fill=tk.X, padx=14, pady=6)
        self._sbtn(f, "💾  Export as GIF",  GREEN_SOFT, self.export_gif, pady=8)

    # ── Right panel: preview ──────────────────────────────────────────────────
    def _build_right(self, parent):
        right = tk.Frame(parent, bg=CREAM,
                         highlightthickness=1, highlightbackground=PINK_LIGHT)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Slide counter & prev/next
        ctrl = tk.Frame(right, bg=CREAM)
        ctrl.pack(fill=tk.X, padx=10, pady=(8, 0))

        self._sbtn(ctrl, "◀", PINK_MID, self.prev_slide, pady=2).pack_forget()
        tk.Button(ctrl, text="◀", font=("Georgia", 10, "bold"),
                  bg=PINK_MID, fg=WHITE, relief=tk.FLAT, bd=0,
                  padx=10, pady=4, activebackground=PINK_DARK,
                  activeforeground=WHITE, cursor="hand2",
                  command=self.prev_slide).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="▶", font=("Georgia", 10, "bold"),
                  bg=PINK_MID, fg=WHITE, relief=tk.FLAT, bd=0,
                  padx=10, pady=4, activebackground=PINK_DARK,
                  activeforeground=WHITE, cursor="hand2",
                  command=self.next_slide).pack(side=tk.LEFT, padx=4)

        self.slide_lbl = tk.Label(ctrl, text="—  /  —",
                                  font=("Georgia", 10, "italic"),
                                  bg=CREAM, fg=TEXT_MID)
        self.slide_lbl.pack(side=tk.LEFT, padx=10)

        tk.Label(right, text="Preview",
                 font=("Georgia", 11, "italic"),
                 bg=CREAM, fg=TEXT_MID).pack(pady=(4, 2))
        tk.Frame(right, bg=PINK_LIGHT, height=1).pack(fill=tk.X, padx=20)

        self.preview_label = tk.Label(
            right, bg=CREAM,
            text="🌸\n\nAdd some photos and\nclick ▶ Play Preview",
            font=("Georgia", 13, "italic"), fg=PINK_MID)
        self.preview_label.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

    # ── Helpers ───────────────────────────────────────────────────────────────
    @staticmethod
    def _sbtn(parent, text, color, cmd, pady=6):
        btn = tk.Button(parent, text=text,
                        font=("Georgia", 10, "bold"),
                        bg=color, fg=WHITE,
                        relief=tk.FLAT, bd=0,
                        padx=14, pady=pady,
                        activebackground=PINK_DARK,
                        activeforeground=WHITE,
                        cursor="hand2", command=cmd)
        btn.pack(fill=tk.X, padx=16, pady=4)
        return btn

    # ══════════════════════════════════════════════════════════════════════════
    #  Photo management
    # ══════════════════════════════════════════════════════════════════════════
    def add_photos(self):
        paths = filedialog.askopenfilenames(
            title="Select Photos",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.webp")])
        for path in paths:
            try:
                img = Image.open(path).convert("RGB")
                self.photos.append(img)
                self.photo_paths.append(path)
                self._add_thumb(img, len(self.photos))
            except Exception as e:
                messagebox.showerror("Error",
                    f"Cannot load:\n{os.path.basename(path)}\n{e}")
        self._update_count()

    def _add_thumb(self, img: Image.Image, index: int):
        thumb = img.copy()
        thumb.thumbnail((70, 54), Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(thumb)

        row = tk.Frame(self.thumb_inner, bg=PINK_PALE, pady=2)
        row.pack(fill=tk.X, padx=4)
        tk.Label(row, image=tk_img, bg=PINK_PALE).pack(side=tk.LEFT, padx=4)
        name = os.path.basename(self.photo_paths[index - 1])
        tk.Label(row, text=f"{index}.  {name[:20]}",
                 font=("Georgia", 8), bg=PINK_PALE,
                 fg=TEXT_DARK, anchor=tk.W).pack(side=tk.LEFT)
        self.thumb_widgets.append((row, tk_img))

    def _update_count(self):
        n = len(self.photos)
        self.count_lbl.config(text=f"{n} photo{'s' if n != 1 else ''} added")
        self.slide_lbl.config(text=f"{self._slide_idx+1}  /  {n}" if n else "—  /  —")
        self.status_var.set(f"{n} photo(s) loaded  ·  Click ▶ Play Preview")

    def remove_last(self):
        if not self.photos:
            return
        self.photos.pop()
        self.photo_paths.pop()
        row, _ = self.thumb_widgets.pop()
        row.destroy()
        self._update_count()

    def clear_all(self):
        self._stop_timer()
        self.photos.clear()
        self.photo_paths.clear()
        for row, _ in self.thumb_widgets:
            row.destroy()
        self.thumb_widgets.clear()
        self._slide_idx = 0
        self.preview_label.config(image="",
            text="🌸\n\nAdd some photos and\nclick ▶ Play Preview")
        self._update_count()

    # ══════════════════════════════════════════════════════════════════════════
    #  Frame rendering
    # ══════════════════════════════════════════════════════════════════════════
    def _canvas_size(self):
        return self.width_var.get(), self.height_var.get()

    def _render_slide(self, img: Image.Image, progress: float = 0.0) -> Image.Image:
        """Render a single photo onto a canvas with optional Ken Burns."""
        cw, ch = self._canvas_size()
        canvas = Image.new("RGB", (cw, ch), PINK_PALE)

        # Ken Burns: gentle zoom
        scale = 1.0
        if self.kenburns_var.get():
            scale = 1.0 + progress * 0.07

        iw, ih = img.size
        ratio = max(cw / iw, ch / ih) * scale
        rw, rh = int(iw * ratio), int(ih * ratio)
        resized = img.resize((rw, rh), Image.Resampling.LANCZOS)

        # Slight pan
        ox = int(progress * cw * 0.02)
        oy = int(progress * ch * 0.02)
        cx = (rw - cw) // 2 + ox
        cy = (rh - ch) // 2 + oy
        cx = max(0, min(cx, rw - cw))
        cy = max(0, min(cy, rh - ch))
        cropped = resized.crop((cx, cy, cx + cw, cy + ch))

        canvas.paste(cropped, (0, 0))
        return canvas

    def _apply_caption(self, canvas: Image.Image, alpha: float = 1.0) -> Image.Image:
        caption = self.caption_var.get().strip()
        if not caption:
            return canvas

        cw, ch = canvas.size
        strip_h = 80
        pos = self.cap_pos_var.get()
        sy = 0 if pos == "top" else (ch - strip_h) // 2 if pos == "mid" else ch - strip_h

        # Overlay with alpha
        overlay = canvas.copy()
        draw = ImageDraw.Draw(overlay)
        draw.rectangle([(0, sy), (cw, sy + strip_h)], fill=PINK_LIGHT)

        font_size = max(28, int(min(cw, ch) * 0.048))
        font = None
        for name in ("georgia.ttf", "Georgia.ttf", "arial.ttf", "Arial.ttf"):
            try:
                font = ImageFont.truetype(name, font_size)
                break
            except Exception:
                pass
        if font is None:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), caption, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = (cw - tw) // 2
        ty = sy + (strip_h - th) // 2

        draw.text((tx + 2, ty + 2), caption, font=font, fill=PINK_MID)
        draw.text((tx, ty),         caption, font=font, fill=PINK_DARK)

        return Image.blend(canvas, overlay, alpha)

    # ── Transitions ──────────────────────────────────────────────────────────
    def _blend_transition(self, from_img: Image.Image,
                          to_img: Image.Image, t: float) -> Image.Image:
        """t goes 0→1. Returns blended frame."""
        mode = self.trans_var.get()
        cw, ch = self._canvas_size()

        if mode == "fade":
            return Image.blend(from_img, to_img, t)

        elif mode == "slide":
            out = Image.new("RGB", (cw, ch))
            offset = int(cw * t)
            # from slides left, to comes from right
            out.paste(from_img.crop((offset, 0, cw, ch)), (0, 0))
            out.paste(to_img.crop((0, 0, offset, ch)), (cw - offset, 0))
            return out

        elif mode == "zoom":
            out = from_img.copy()
            scale = 0.6 + t * 0.4
            nw, nh = int(cw * scale), int(ch * scale)
            zoomed = to_img.resize((nw, nh), Image.Resampling.LANCZOS)
            px, py = (cw - nw) // 2, (ch - nh) // 2
            alpha_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            z_rgba = zoomed.convert("RGBA")
            # fade in
            r, g, b, a = z_rgba.split()
            a = a.point(lambda x: int(x * t))
            z_rgba = Image.merge("RGBA", (r, g, b, a))
            alpha_layer.paste(z_rgba, (px, py))
            out_rgba = out.convert("RGBA")
            out_rgba = Image.alpha_composite(out_rgba, alpha_layer)
            return out_rgba.convert("RGB")

        elif mode == "heart":
            return self._heart_wipe(from_img, to_img, t)

        return Image.blend(from_img, to_img, t)

    def _heart_wipe(self, from_img: Image.Image,
                    to_img: Image.Image, t: float) -> Image.Image:
        cw, ch = self._canvas_size()
        mask = Image.new("L", (cw, ch), 0)
        draw = ImageDraw.Draw(mask)

        # Heart parametric — scaled by t
        steps = 120
        max_r = math.sqrt(cw**2 + ch**2)
        size  = t * max_r * 0.065
        if size < 1:
            return from_img.copy()

        pts = []
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            x = 16 * math.sin(a) ** 3
            y = -(13*math.cos(a) - 5*math.cos(2*a) - 2*math.cos(3*a) - math.cos(4*a))
            pts.append((cw//2 + x * size, ch//2 + y * size))

        draw.polygon(pts, fill=255)
        result = from_img.copy()
        result.paste(to_img, (0, 0), mask=mask)
        return result

    # ══════════════════════════════════════════════════════════════════════════
    #  Playback
    # ══════════════════════════════════════════════════════════════════════════
    def _show_frame(self, frame: Image.Image):
        """Resize and show a PIL frame in the preview label."""
        self.root.update_idletasks()
        pw = max(self.preview_label.winfo_width() - 20, 400)
        ph = max(self.preview_label.winfo_height() - 20, 300)
        cw, ch = frame.size
        ratio = min(pw / cw, ph / ch)
        prev = frame.resize((int(cw * ratio), int(ch * ratio)),
                             Image.Resampling.LANCZOS)
        self._tk_frame = ImageTk.PhotoImage(prev)
        self.preview_label.config(image=self._tk_frame, text="")
        n = len(self.photos)
        self.slide_lbl.config(text=f"{self._slide_idx+1}  /  {n}")

    def _stop_timer(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self._playing = False
        self._in_transition = False
        self._trans_step = 0

    def play_preview(self):
        if not self.photos:
            messagebox.showwarning("No Photos", "Please add at least one photo first!")
            return
        self._playing = True
        self._tick_show()

    def _tick_show(self):
        if not self._playing or not self.photos:
            return
        n = len(self.photos)
        dur_ms = self.dur_var.get() * 1000
        # Render current slide at progress=1 (end of Ken Burns)
        frame = self._render_slide(self.photos[self._slide_idx], progress=1.0)
        frame = self._apply_caption(frame)
        self._show_frame(frame)
        self.status_var.set(
            f"Playing  ·  Slide {self._slide_idx+1}/{n}  ·  {self.trans_var.get()} transition")
        if n == 1:
            # Loop single photo
            self._after_id = self.root.after(int(dur_ms), self._tick_show)
        else:
            self._after_id = self.root.after(int(dur_ms), self._start_transition)

    def _start_transition(self):
        if not self._playing or not self.photos:
            return
        self._in_transition = True
        self._trans_step = 0
        self._tick_transition()

    def _tick_transition(self):
        if not self._playing or not self.photos:
            return
        n   = len(self.photos)
        steps = self.TRANS_STEPS
        step_ms = self.TRANS_MS // steps

        t = self._trans_step / steps
        next_idx = (self._slide_idx + 1) % n
        from_f = self._render_slide(self.photos[self._slide_idx], progress=1.0)
        to_f   = self._render_slide(self.photos[next_idx],       progress=0.0)
        blended = self._blend_transition(from_f, to_f, t)
        blended = self._apply_caption(blended, alpha=t)
        self._show_frame(blended)

        self._trans_step += 1
        if self._trans_step <= steps:
            self._after_id = self.root.after(step_ms, self._tick_transition)
        else:
            self._slide_idx = next_idx
            self._in_transition = False
            self._after_id = self.root.after(0, self._tick_show)

    def pause_preview(self):
        self._stop_timer()
        self.status_var.set("Paused  ·  Click ▶ Play Preview to resume")

    def restart_preview(self):
        self._stop_timer()
        self._slide_idx = 0
        if self.photos:
            frame = self._render_slide(self.photos[0], progress=0.0)
            frame = self._apply_caption(frame)
            self._show_frame(frame)
            self.status_var.set("Restarted  ·  Click ▶ Play Preview")

    def prev_slide(self):
        if not self.photos:
            return
        self._stop_timer()
        self._slide_idx = (self._slide_idx - 1) % len(self.photos)
        frame = self._render_slide(self.photos[self._slide_idx], progress=0.5)
        frame = self._apply_caption(frame)
        self._show_frame(frame)

    def next_slide(self):
        if not self.photos:
            return
        self._stop_timer()
        self._slide_idx = (self._slide_idx + 1) % len(self.photos)
        frame = self._render_slide(self.photos[self._slide_idx], progress=0.5)
        frame = self._apply_caption(frame)
        self._show_frame(frame)

    # ══════════════════════════════════════════════════════════════════════════
    #  GIF Export
    # ══════════════════════════════════════════════════════════════════════════
    def export_gif(self):
        if not self.photos:
            messagebox.showwarning("Not Ready", "Please add photos first!")
            return
        if not HAS_IMAGEIO:
            messagebox.showerror("Missing Library",
                "Please install imageio:\n\n  pip install imageio\n\nThen restart the app.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".gif",
            filetypes=[("Animated GIF", "*.gif")],
            initialfile="mothers_day_slideshow.gif")
        if not path:
            return

        self._stop_timer()
        self.status_var.set("Rendering GIF frames... please wait 🌸")
        self.root.update()

        n = len(self.photos)
        SHOW_FRAMES  = 12
        TRANS_FRAMES = 8
        dur_per_show  = self.dur_var.get() / SHOW_FRAMES
        dur_per_trans = self.TRANS_MS / 1000 / TRANS_FRAMES

        frames, durations = [], []

        try:
            for i in range(n):
                # Show frames
                for f in range(SHOW_FRAMES):
                    p = f / SHOW_FRAMES
                    img = self._render_slide(self.photos[i], progress=p)
                    img = self._apply_caption(img, alpha=min(f * 0.15 + 0.1, 1.0))
                    # Resize to max 800px wide for reasonable GIF size
                    cw, ch = img.size
                    if cw > 800:
                        scale = 800 / cw
                        img = img.resize((800, int(ch * scale)), Image.Resampling.LANCZOS)
                    frames.append(img)
                    durations.append(dur_per_show)
                    self.status_var.set(
                        f"Rendering slide {i+1}/{n}, frame {f+1}/{SHOW_FRAMES}...")
                    self.root.update()

                # Transition frames
                if n > 1:
                    ni = (i + 1) % n
                    f0 = self._render_slide(self.photos[i],  progress=1.0)
                    f1 = self._render_slide(self.photos[ni], progress=0.0)
                    for tf in range(TRANS_FRAMES):
                        t = tf / TRANS_FRAMES
                        blended = self._blend_transition(f0, f1, t)
                        blended = self._apply_caption(blended)
                        cw, ch = blended.size
                        if cw > 800:
                            scale = 800 / cw
                            blended = blended.resize((800, int(ch * scale)),
                                                      Image.Resampling.LANCZOS)
                        frames.append(blended)
                        durations.append(dur_per_trans)

            self.status_var.set("Saving GIF... 🌸")
            self.root.update()

            # Convert to palettised for GIF
            pil_frames = [f.convert("P", palette=Image.ADAPTIVE, colors=256)
                          for f in frames]
            dur_ms = [int(d * 1000) for d in durations]

            # imageio write
            imageio.mimsave(path, frames,
                            format="GIF",
                            duration=dur_ms,
                            loop=0)

            self.status_var.set(f"Saved ✨  {path}")
            messagebox.showinfo("Saved!", f"Your slideshow GIF has been saved! 🌸\n\n{path}")

        except Exception as e:
            messagebox.showerror("Export Error", str(e))
            self.status_var.set(f"Error: {e}")


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = VideoMaker(root)
    root.mainloop()