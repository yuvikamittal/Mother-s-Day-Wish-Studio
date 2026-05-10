from tkinter import *
from tkinter import filedialog, messagebox, colorchooser
from PIL import Image, ImageTk, ImageDraw, ImageFilter, ImageFont
import os
import math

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

class CollageMaker:
    def __init__(self, root):
        self.root = root
        self.root.title("Collage Maker 🌸")
        self.root.geometry("1530x790+0+0")
        self.root.config(bg=PINK_PALE)
        self.root.resizable(True, True)
        self.root.state("zoomed")

        self.photos      = []
        self.photo_paths = []
        self.thumb_widgets = []
        self.final_collage = None
        self.tk_preview    = None

        self.bg_color     = PINK_PALE
        self.border_color = WHITE
        self.gap_size     = 12
        self.border_size  = 14
        self.collage_w    = 1200
        self.collage_h    = 900
        self.layout_var   = StringVar(value="mixed")
        self.caption_var  = StringVar(value="Happy Mother's Day 🌸")

        self.build_ui()

    def build_ui(self):

        # ── Top header ──────────────────────────────────────────
        header = Frame(self.root, bg=PINK_MID, pady=0)
        header.pack(fill=X)

        # Decorative strip
        Frame(self.root, bg=PINK_LIGHT, height=3).pack(fill=X)

        inner_h = Frame(header, bg=PINK_MID)
        inner_h.pack(pady=10)

        Label(inner_h,
              text="🌸  Mother's Day Collage Maker  🌸",
              font=("Georgia", 22, "bold italic"),
              bg=PINK_MID, fg=WHITE).pack()

        Label(inner_h,
              text="craft something beautiful for her",
              font=("Georgia", 10, "italic"),
              bg=PINK_MID, fg=PINK_PALE).pack()

        Frame(self.root, bg=PINK_LIGHT, height=3).pack(fill=X)

        # ── Body ────────────────────────────────────────────────
        body = Frame(self.root, bg=PINK_PALE)
        body.pack(fill=BOTH, expand=True, padx=14, pady=10)

        # ── LEFT PANEL ──────────────────────────────────────────
        left = Frame(body, bg=WHITE, bd=0, width=270,
                     highlightthickness=1, highlightbackground=PINK_LIGHT)
        left.pack(side=LEFT, fill=Y, padx=(0, 10))
        left.pack_propagate(False)

        Label(left, text="Your Photos",
              font=("Georgia", 13, "bold"),
              bg=WHITE, fg=TEXT_DARK).pack(pady=(14, 4))

        Label(left, text="select one or many at once",
              font=("Georgia", 9, "italic"),
              bg=WHITE, fg=TEXT_MID).pack(pady=(0, 8))

        Frame(left, bg=PINK_LIGHT, height=1).pack(fill=X, padx=14)

        # Buttons
        def styled_btn(parent, text, color, cmd, pady=6):
            btn = Button(parent, text=text,
                         font=("Georgia", 10, "bold"),
                         bg=color, fg=WHITE,
                         relief=FLAT, bd=0,
                         padx=14, pady=pady,
                         activebackground=PINK_DARK,
                         activeforeground=WHITE,
                         cursor="hand2",
                         command=cmd)
            btn.pack(fill=X, padx=16, pady=4)
            return btn

        styled_btn(left, "+ Add Photos",    PINK_DARK,   self.add_photos, pady=8)
        styled_btn(left, "✕  Remove Last",  PINK_MID,    self.remove_last)
        styled_btn(left, "🗑  Clear All",    BROWN_SOFT,  self.clear_all)

        Frame(left, bg=PINK_LIGHT, height=1).pack(fill=X, padx=14, pady=6)

        # Scrollable photo list
        list_outer = Frame(left, bg=WHITE)
        list_outer.pack(fill=BOTH, expand=True, padx=8, pady=4)

        self.thumb_canvas = Canvas(list_outer, bg=PINK_PALE,
                                   highlightthickness=0, bd=0)
        sb = Scrollbar(list_outer, orient=VERTICAL,
                       command=self.thumb_canvas.yview)
        self.thumb_canvas.configure(yscrollcommand=sb.set)
        sb.pack(side=RIGHT, fill=Y)
        self.thumb_canvas.pack(fill=BOTH, expand=True)

        self.thumb_inner = Frame(self.thumb_canvas, bg=PINK_PALE)
        self.thumb_canvas.create_window((0, 0), window=self.thumb_inner, anchor=NW)
        self.thumb_inner.bind("<Configure>", lambda e:
            self.thumb_canvas.configure(
                scrollregion=self.thumb_canvas.bbox("all")))

        self.count_lbl = Label(left,
                               text="0 photos",
                               font=("Georgia", 9, "italic"),
                               bg=WHITE, fg=PINK_DARK)
        self.count_lbl.pack(pady=8)


        #MIDDLE SETTINGS PANEL 
        mid = Frame(body, bg=WHITE, width=260,
                    highlightthickness=1,
                    highlightbackground=PINK_LIGHT)
        mid.pack(side=LEFT, fill=Y, padx=(0, 10))
        mid.pack_propagate(False)

        #Scroll container 
        mid_outer = Frame(mid, bg=WHITE)
        mid_outer.pack(fill=BOTH, expand=True, padx=8, pady=4)

        self.mid_canvas = Canvas(mid_outer, bg=PINK_PALE,
                                highlightthickness=0, bd=0)

        sb_mid = Scrollbar(mid_outer, orient=VERTICAL,
                        command=self.mid_canvas.yview)

        self.mid_canvas.configure(yscrollcommand=sb_mid.set)

        sb_mid.pack(side=RIGHT, fill=Y)
        self.mid_canvas.pack(fill=BOTH, expand=True)

        #Inner frame (where all settings go)
        self.mid_inner = Frame(self.mid_canvas, bg=PINK_PALE)

        self.mid_canvas.create_window((0, 0), window=self.mid_inner, anchor=NW)

        self.mid_inner.bind("<Configure>", lambda e:
            self.mid_canvas.configure(
                scrollregion=self.mid_canvas.bbox("all"))
        )


        def section(txt):
            Label(self.mid_inner, text=txt,
                  font=("Georgia", 9, "bold"),
                  bg=WHITE, fg=PINK_DARK).pack(pady=(10, 0), anchor=W, padx=16)

        def slider(varname, default, lo, hi):
            var = IntVar(value=default)
            setattr(self, varname, var)
            row = Frame(self.mid_inner, bg=WHITE)
            row.pack(fill=X, padx=16)
            Scale(row, from_=lo, to=hi, orient=HORIZONTAL,
                  variable=var, bg=WHITE, fg=TEXT_DARK,
                  troughcolor=PINK_LIGHT, highlightthickness=0,
                  length=160, showvalue=True,
                  font=("Georgia", 8)
                  ).pack(side=LEFT)

        section("Canvas Size")
        Label(self.mid_inner, text="Width", font=("Georgia", 8), bg=WHITE, fg=TEXT_MID).pack(anchor=W, padx=16)
        slider("width_var", 1200, 600, 3000)
        Label(self.mid_inner, text="Height", font=("Georgia", 8), bg=WHITE, fg=TEXT_MID).pack(anchor=W, padx=16)
        slider("height_var", 900, 400, 3000)

        section("Spacing")
        Label(self.mid_inner, text="Gap", font=("Georgia", 8), bg=WHITE, fg=TEXT_MID).pack(anchor=W, padx=16)
        slider("gap_var", 12, 0, 60)
        Label(self.mid_inner, text="Border", font=("Georgia", 8), bg=WHITE, fg=TEXT_MID).pack(anchor=W, padx=16)
        slider("border_var", 14, 0, 50)

        section("Layout")
        layouts = [
            ("Mixed  (1 big + small)",  "mixed"),
            ("Grid   (equal boxes)",     "grid"),
            ("2 Columns",                "2col"),
        ]
        for txt, val in layouts:
            Radiobutton(self.mid_inner, text=txt,
                        variable=self.layout_var, value=val,
                        font=("Georgia", 9),
                        bg=WHITE, fg=TEXT_DARK,
                        selectcolor=PINK_LIGHT,
                        activebackground=WHITE,
                        cursor="hand2").pack(anchor=W, padx=20)

        section("Caption (optional)")
        Entry(self.mid_inner, textvariable=self.caption_var,
              font=("Georgia", 9),
              bg=PINK_PALE, fg=TEXT_DARK,
              relief=FLAT, bd=0,
              highlightthickness=1,
              highlightbackground=PINK_MID).pack(fill=X, padx=16, ipady=4)

        Frame(self.mid_inner, bg=PINK_LIGHT, height=1).pack(fill=X, padx=14, pady=10)

        # Generate button — prominent
        gen_btn = Button(self.mid_inner,
                         text="✨  Generate Collage",
                         font=("Georgia", 12, "bold"),
                         bg=PINK_DARK, fg=WHITE,
                         relief=FLAT, bd=0,
                         padx=10, pady=10,
                         activebackground=BROWN_SOFT,
                         activeforeground=WHITE,
                         cursor="hand2",
                         command=self.generate_collage)
        gen_btn.pack(fill=X, padx=16, pady=(0, 6))

        save_btn = Button(self.mid_inner,
                          text="💾  Save Collage",
                          font=("Georgia", 11, "bold"),
                          bg=GREEN_SOFT, fg=WHITE,
                          relief=FLAT, bd=0,
                          padx=10, pady=8,
                          activebackground=BROWN_SOFT,
                          activeforeground=WHITE,
                          cursor="hand2",
                          command=self.save_collage)
        save_btn.pack(fill=X, padx=16)

        #RIGHT PREVIEW PANEL
        right = Frame(body, bg=CREAM,
                      highlightthickness=1,
                      highlightbackground=PINK_LIGHT)
        right.pack(side=LEFT, fill=BOTH, expand=True)

        Label(right, text="Preview",
              font=("Georgia", 11, "italic"),
              bg=CREAM, fg=TEXT_MID).pack(pady=(10, 4))

        Frame(right, bg=PINK_LIGHT, height=1).pack(fill=X, padx=20)

        self.preview_label = Label(
            right, bg=CREAM,
            text="🌸\n\nAdd some photos and\nclick Generate Collage",
            font=("Georgia", 13, "italic"),
            fg=PINK_MID
        )
        self.preview_label.pack(expand=True, fill=BOTH, padx=10, pady=10)

        #Status bar
        self.status_var = StringVar(value="Ready  ·  Add photos to begin")
        Label(self.root,
              textvariable=self.status_var,
              font=("Georgia", 9, "italic"),
              bg=PINK_LIGHT, fg=BROWN_SOFT,
              anchor=W, padx=14, pady=4
              ).pack(fill=X, side=BOTTOM)

    #ADD PHOTOS
    
    def add_photos(self):
        paths = filedialog.askopenfilenames(
            title="Select Photos",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.webp")]
        )
        for path in paths:
            try:
                img = Image.open(path).convert("RGB")
                self.photos.append(img)
                self.photo_paths.append(path)
                self._add_thumb(img, len(self.photos))
            except Exception as e:
                messagebox.showerror("Error", f"Cannot load:\n{os.path.basename(path)}\n{e}")

        self._update_count()

    def _add_thumb(self, img, index):
        thumb = img.copy()
        thumb.thumbnail((72, 56), Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(thumb)

        row = Frame(self.thumb_inner, bg=PINK_PALE, pady=2)
        row.pack(fill=X, padx=4)

        Label(row, image=tk_img, bg=PINK_PALE).pack(side=LEFT, padx=4)
        name = os.path.basename(self.photo_paths[index - 1])
        Label(row,
              text=f"{index}.  {name[:20]}",
              font=("Georgia", 8),
              bg=PINK_PALE, fg=TEXT_DARK,
              anchor=W).pack(side=LEFT)

        self.thumb_widgets.append((row, tk_img))

    def _update_count(self):
        n = len(self.photos)
        self.count_lbl.config(text=f"{n} photo{'s' if n != 1 else ''} added")
        self.status_var.set(
            f"{n} photo(s) loaded  ·  Click ✨ Generate Collage"
        )

    def remove_last(self):
        if not self.photos:
            return
        self.photos.pop()
        self.photo_paths.pop()
        row, _ = self.thumb_widgets.pop()
        row.destroy()
        self._update_count()

    def clear_all(self):
        self.photos.clear()
        self.photo_paths.clear()
        for row, _ in self.thumb_widgets:
            row.destroy()
        self.thumb_widgets.clear()
        self.final_collage = None
        self.preview_label.config(image="", text="🌸\n\nAdd some photos and\nclick Generate Collage")
        self._update_count()

    #GENERATE COLLAGE
    def generate_collage(self):
        if not self.photos:
            messagebox.showwarning("No Photos", "Please add at least one photo first!")
            return

        n   = len(self.photos)
        cw  = self.width_var.get()
        ch  = self.height_var.get()
        gap = self.gap_var.get()
        brd = self.border_var.get()

        self.status_var.set("Generating your collage... 🌸")
        self.root.update()

        try:
            # Base canvas — soft pink background
            canvas = Image.new("RGB", (cw, ch), PINK_PALE)

            layout = self.layout_var.get()

            if layout == "mixed":
                self._layout_mixed(canvas, n, cw, ch, gap, brd)
            elif layout == "grid":
                self._layout_grid(canvas, n, cw, ch, gap, brd)
            else:
                self._layout_2col(canvas, n, cw, ch, gap, brd)

            # Optional caption at bottom
            caption = self.caption_var.get().strip()
            if caption:
                canvas = self._add_caption(canvas, caption, cw, ch)

            self.final_collage = canvas

            # Preview
            self.root.update_idletasks()
            pw = max(self.preview_label.winfo_width() - 20, 400)
            ph = max(self.preview_label.winfo_height() - 20, 400)
            ratio = min(pw / cw, ph / ch)
            prev = canvas.resize((int(cw * ratio), int(ch * ratio)),
                                  Image.Resampling.LANCZOS)
            self.tk_preview = ImageTk.PhotoImage(prev)
            self.preview_label.config(image=self.tk_preview, text="")

            self.status_var.set(
                f"Done! ✨  {cw}×{ch}px  ·  {n} photos  ·  {layout} layout"
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set(f"Error: {e}")


    #LAYOUT: MIXED  (1 big left + small stack right)

    def _layout_mixed(self, canvas, n, cw, ch, gap, brd):

        cap_h  = 80 if self.caption_var.get().strip() else 0
        inner_h = ch - cap_h

        if n == 1:
            self._paste(canvas, self.photos[0],
                        brd, brd, cw - 2*brd, inner_h - 2*brd)
            return

        big_w = int(cw * 0.58) - brd - gap // 2
        big_h = inner_h - 2 * brd
        self._paste(canvas, self.photos[0], brd, brd, big_w, big_h)

        small_n   = n - 1
        right_x   = brd + big_w + gap
        right_w   = cw - right_x - brd
        small_h   = (inner_h - 2*brd - gap*(small_n - 1)) // small_n

        for i in range(small_n):
            sy = brd + i * (small_h + gap)
            self._paste(canvas, self.photos[i + 1],
                        right_x, sy, right_w, small_h)

    #LAYOUT: GRID
    def _layout_grid(self, canvas, n, cw, ch, gap, brd):
        cap_h  = 80 if self.caption_var.get().strip() else 0
        inner_h = ch - cap_h

        cols = math.ceil(math.sqrt(n))
        rows = math.ceil(n / cols)
        cell_w = (cw - 2*brd - gap*(cols-1)) // cols
        cell_h = (inner_h - 2*brd - gap*(rows-1)) // rows

        for i, img in enumerate(self.photos):
            r, c = divmod(i, cols)
            x = brd + c*(cell_w + gap)
            y = brd + r*(cell_h + gap)
            self._paste(canvas, img, x, y, cell_w, cell_h)


    #LAYOUT: 2 COLUMNS

    def _layout_2col(self, canvas, n, cw, ch, gap, brd):
        cap_h  = 80 if self.caption_var.get().strip() else 0
        inner_h = ch - cap_h

        cols = 2
        rows = math.ceil(n / cols)
        cell_w = (cw - 2*brd - gap) // 2
        cell_h = (inner_h - 2*brd - gap*(rows-1)) // rows

        for i, img in enumerate(self.photos):
            r, c = divmod(i, cols)
            x = brd + c*(cell_w + gap)
            y = brd + r*(cell_h + gap)
            self._paste(canvas, img, x, y, cell_w, cell_h)


    def _paste(self, canvas, img, x, y, w, h):
        if w <= 0 or h <= 0:
            return

        brd = 10   # inner white polaroid border
        inner_w = w - 2*brd
        inner_h = h - 2*brd

        if inner_w <= 0 or inner_h <= 0:
            inner_w, inner_h, brd = w, h, 0

        # White card background
        card = Image.new("RGB", (w, h), WHITE)

        # Resize & crop photo
        iw, ih = img.size
        scale = max(inner_w / iw, inner_h / ih)
        rw, rh = int(iw * scale), int(ih * scale)
        resized = img.resize((rw, rh), Image.Resampling.LANCZOS)
        cx = (rw - inner_w) // 2
        cy = (rh - inner_h) // 2
        cropped = resized.crop((cx, cy, cx + inner_w, cy + inner_h))

        card.paste(cropped, (brd, brd))
        canvas.paste(card, (x, y))

    def _add_caption(self, canvas, text, cw, ch):
        draw = ImageDraw.Draw(canvas)
        cap_h = 80

        # Soft pink strip at bottom
        strip = Image.new("RGB", (cw, cap_h), PINK_LIGHT)
        canvas.paste(strip, (0, ch - cap_h))

        # Try to use a nicer font, fallback to default
        font_size = 36
        try:
            font = ImageFont.truetype("georgia.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

        draw = ImageDraw.Draw(canvas)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        tx = (cw - tw) // 2
        ty = ch - cap_h + (cap_h - (bbox[3] - bbox[1])) // 2

        # Soft shadow
        draw.text((tx + 2, ty + 2), text, font=font, fill=PINK_MID)
        draw.text((tx, ty), text, font=font, fill=PINK_DARK)

        return canvas


    def save_collage(self):
        if self.final_collage is None:
            messagebox.showwarning("Not Ready", "Please generate a collage first!")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg")]
        )
        if path:
            self.final_collage.save(path, quality=95)
            self.status_var.set(f"Saved ✨  {path}")
            messagebox.showinfo("Saved!", "Your collage has been saved! 🌸")


if __name__ == "__main__":
    root = Tk()
    app = CollageMaker(root)
    root.mainloop()    