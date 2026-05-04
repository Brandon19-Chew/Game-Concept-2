import tkinter as tk
from tkinter import messagebox
import random
import math

# ─── Item Data ────────────────────────────────────────────────────────────────
ITEMS = [
    {"name": "Iron Sword",      "icon": "⚔",  "rarity": "Common",    "desc": "A sturdy iron blade forged in the northern smithy.",   "value": 50,   "stackable": False},
    {"name": "Fire Staff",      "icon": "🔥",  "rarity": "Rare",      "desc": "Crackles with inner flame. Burns on contact.",         "value": 300,  "stackable": False},
    {"name": "Health Potion",   "icon": "🧪",  "rarity": "Common",    "desc": "Restores 50 HP when consumed.",                       "value": 30,   "stackable": True},
    {"name": "Mana Crystal",    "icon": "💎",  "rarity": "Uncommon",  "desc": "A shimmering gem that restores 30 MP.",                "value": 80,   "stackable": True},
    {"name": "Dragon Scale",    "icon": "🐉",  "rarity": "Epic",      "desc": "Scales of an ancient dragon. Near-indestructible.",   "value": 800,  "stackable": False},
    {"name": "Shadow Cloak",    "icon": "🧥",  "rarity": "Rare",      "desc": "Grants brief invisibility to the wearer.",            "value": 400,  "stackable": False},
    {"name": "Gold Coin",       "icon": "🪙",  "rarity": "Common",    "desc": "Standard currency of the realm.",                     "value": 1,    "stackable": True},
    {"name": "Thunder Bow",     "icon": "🏹",  "rarity": "Epic",      "desc": "Each arrow crackles with lightning.",                 "value": 750,  "stackable": False},
    {"name": "Ancient Tome",    "icon": "📖",  "rarity": "Legendary", "desc": "Contains forbidden knowledge from a lost age.",       "value": 2000, "stackable": False},
    {"name": "Iron Shield",     "icon": "🛡",  "rarity": "Common",    "desc": "Blocks basic attacks reliably.",                      "value": 60,   "stackable": False},
    {"name": "Speed Elixir",    "icon": "⚗",  "rarity": "Uncommon",  "desc": "+20% movement speed for 60 seconds.",                "value": 120,  "stackable": True},
    {"name": "Phoenix Feather", "icon": "🪶",  "rarity": "Legendary", "desc": "Auto-revives the bearer once upon death.",            "value": 5000, "stackable": False},
    {"name": "Frost Shard",     "icon": "❄",  "rarity": "Uncommon",  "desc": "Freezes nearby enemies for 3 seconds.",               "value": 95,   "stackable": True},
    {"name": "War Horn",        "icon": "📯",  "rarity": "Rare",      "desc": "Summons nearby allies to battle.",                    "value": 350,  "stackable": False},
    {"name": "Soul Gem",        "icon": "🔮",  "rarity": "Epic",      "desc": "Traps the soul of a defeated enemy.",                 "value": 900,  "stackable": False},
]

# Rarity sort order: Legendary first → Common last
RARITY_ORDER = {"Legendary": 0, "Epic": 1, "Rare": 2, "Uncommon": 3, "Common": 4}

RARITY_COLOR = {
    "Common":    "#b4b4b4",
    "Uncommon":  "#3cc83c",
    "Rare":      "#3c78dc",
    "Epic":      "#a03cdc",
    "Legendary": "#dc8c14",
}
RARITY_BG = {
    "Common":    "#252535",
    "Uncommon":  "#182818",
    "Rare":      "#181838",
    "Epic":      "#281838",
    "Legendary": "#2a1a00",
}

COLS      = 8
ROWS      = 4
TOTAL     = COLS * ROWS
SLOT_SIZE = 70
PADDING   = 8

BG          = "#0d0b14"
PANEL       = "#1a1528"
PANEL2      = "#221d35"
SLOT_NORMAL = "#2a2142"
SLOT_HOVER  = "#3d3260"
SLOT_DRAG   = "#524580"
SLOT_BORDER = "#5a4890"
GOLD        = "#c8a832"
GOLD2       = "#e8c84a"
WHITE       = "#f0ebff"
GRAY        = "#8278a0"
RED         = "#c84040"
GREEN       = "#3cc83c"


# ─── Tooltip ─────────────────────────────────────────────────────────────────
class Tooltip:
    def __init__(self, root):
        self.root = root
        self.win  = None

    def show(self, item, rx, ry):
        self.hide()
        self.win = tk.Toplevel(self.root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg="#0d0b1e")

        rc = RARITY_COLOR[item["rarity"]]
        outer = tk.Frame(self.win, bg="#0d0b1e",
                         highlightbackground=rc, highlightthickness=2)
        outer.pack()

        tk.Label(outer, text=item["name"],
                 font=("Georgia", 13, "bold"),
                 fg=rc, bg="#0d0b1e").pack(anchor="w", padx=12, pady=(9, 0))
        tk.Label(outer, text=item["rarity"],
                 font=("Georgia", 10, "italic"),
                 fg=GRAY, bg="#0d0b1e").pack(anchor="w", padx=12)
        tk.Frame(outer, height=1, bg="#2a2050").pack(fill="x", padx=10, pady=5)
        tk.Label(outer, text=item["desc"],
                 font=("Georgia", 11),
                 fg=WHITE, bg="#0d0b1e",
                 wraplength=210, justify="left").pack(anchor="w", padx=12)
        tk.Label(outer, text=f"Value:  {item['value']:,} gold",
                 font=("Georgia", 11, "bold"),
                 fg=GOLD, bg="#0d0b1e").pack(anchor="w", padx=12, pady=(5, 10))

        self.win.update_idletasks()
        tw = self.win.winfo_width()
        th = self.win.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        tx = min(rx + 16, sw - tw - 12)
        ty = min(ry + 16, sh - th - 12)
        self.win.geometry(f"+{tx}+{ty}")

    def hide(self):
        if self.win:
            try:
                self.win.destroy()
            except Exception:
                pass
            self.win = None


# ─── Inventory Window ────────────────────────────────────────────────────────
class InventoryWindow:
    def __init__(self, root, slots, refresh_cb):
        self.root       = root
        self.slots      = slots
        self.refresh_cb = refresh_cb
        self.tooltip    = Tooltip(root)
        self.drag_src   = None
        self.hover_idx  = -1

        # Use overrideredirect to remove the OS title bar (eliminates the second X)
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)          # ← hides OS title bar & its X button
        self.win.configure(bg=PANEL)
        self.win.resizable(False, False)

        # Allow dragging the window by its header
        self._drag_x = 0
        self._drag_y = 0

        self.win.bind("<Escape>", lambda e: self._close())
        self._build()
        self._center()
        self.win.lift()
        self.win.focus_force()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build(self):
        # ── Custom title bar (replaces OS one) ──
        hdr = tk.Frame(self.win, bg=PANEL2, pady=10, cursor="fleur")
        hdr.pack(fill="x")

        # Drag support on the header
        hdr.bind("<ButtonPress-1>",   self._drag_start)
        hdr.bind("<B1-Motion>",       self._drag_move)

        tk.Label(hdr, text="⚔   INVENTORY BAG   ⚔",
                 font=("Georgia", 14, "bold"),
                 fg=GOLD2, bg=PANEL2,
                 cursor="fleur").pack(side="left", padx=16)

        # ONE close button — only the custom one, no OS X
        close_btn = tk.Button(hdr, text="✕",
                              font=("Georgia", 13, "bold"),
                              fg=GRAY, bg=PANEL2,
                              activeforeground=RED,
                              activebackground=PANEL2,
                              relief="flat", bd=0,
                              cursor="hand2",
                              command=self._close)
        close_btn.pack(side="right", padx=12)
        close_btn.bind("<Enter>", lambda e: close_btn.config(fg=RED))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg=GRAY))

        # Thin gold separator under header
        tk.Frame(self.win, height=2, bg=GOLD).pack(fill="x")

        # ── Sub-header: stats + sort button ──
        sub = tk.Frame(self.win, bg=PANEL, pady=7)
        sub.pack(fill="x", padx=14)

        self.lbl_items = tk.Label(sub, font=("Georgia", 11), fg=GRAY, bg=PANEL)
        self.lbl_items.pack(side="left")

        self.lbl_gold = tk.Label(sub, font=("Georgia", 11, "bold"), fg=GOLD, bg=PANEL)
        self.lbl_gold.pack(side="right")

        # Sort by Rarity button
        sort_btn = tk.Button(sub, text="⬆ Sort by Rarity",
                             font=("Georgia", 10, "bold"),
                             fg=GOLD2, bg=PANEL2,
                             activeforeground=WHITE,
                             activebackground=SLOT_HOVER,
                             relief="flat", bd=0,
                             padx=10, pady=3,
                             cursor="hand2",
                             command=self._sort_by_rarity)
        sort_btn.pack(side="left", padx=(14, 0))
        sort_btn.bind("<Enter>", lambda e: sort_btn.config(bg=SLOT_HOVER, fg=WHITE))
        sort_btn.bind("<Leave>", lambda e: sort_btn.config(bg=PANEL2,     fg=GOLD2))

        tk.Frame(self.win, height=1, bg="#2a2050").pack(fill="x", padx=10)

        # ── Grid canvas ──
        cw = COLS * SLOT_SIZE + (COLS + 1) * PADDING
        ch = ROWS * SLOT_SIZE + (ROWS + 1) * PADDING
        self.cv = tk.Canvas(self.win, width=cw, height=ch,
                            bg=PANEL, highlightthickness=0)
        self.cv.pack(padx=14, pady=12)

        self.cv.bind("<Motion>",          self._on_motion)
        self.cv.bind("<ButtonPress-1>",   self._on_press)
        self.cv.bind("<ButtonRelease-1>", self._on_release)
        self.cv.bind("<Leave>",           self._on_leave)

        self._redraw_all()

    # ── Window drag ───────────────────────────────────────────────────────────
    def _drag_start(self, event):
        self._drag_x = event.x_root - self.win.winfo_x()
        self._drag_y = event.y_root - self.win.winfo_y()

    def _drag_move(self, event):
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.win.geometry(f"+{x}+{y}")

    # ── Sort by rarity ────────────────────────────────────────────────────────
    def _sort_by_rarity(self):
        """Pack all items to front slots, sorted Legendary → Common."""
        items = [s for s in self.slots if s is not None]
        items.sort(key=lambda it: RARITY_ORDER[it["rarity"]])
        for i in range(TOTAL):
            self.slots[i] = items[i] if i < len(items) else None
        self.hover_idx = -1
        self.drag_src  = None
        self._redraw_all()
        self.refresh_cb()

    # ── Geometry helpers ──────────────────────────────────────────────────────
    def _slot_xy(self, idx):
        col = idx % COLS
        row = idx // COLS
        x = PADDING + col * (SLOT_SIZE + PADDING)
        y = PADDING + row * (SLOT_SIZE + PADDING)
        return x, y

    def _slot_at(self, cx, cy):
        for i in range(TOTAL):
            x, y = self._slot_xy(i)
            if x <= cx < x + SLOT_SIZE and y <= cy < y + SLOT_SIZE:
                return i
        return -1

    # ── Drawing ───────────────────────────────────────────────────────────────
    def _redraw_all(self):
        self.cv.delete("all")
        for i in range(TOTAL):
            self._draw_slot(i)
        self._update_hud()

    def _draw_slot(self, i, hover=False, drag_src=False):
        self.cv.delete(f"s{i}")
        tag = f"s{i}"
        x, y   = self._slot_xy(i)
        x2, y2 = x + SLOT_SIZE, y + SLOT_SIZE

        if drag_src:
            fill, outline, dash = SLOT_DRAG, SLOT_BORDER, (4, 4)
        elif hover:
            fill, outline, dash = SLOT_HOVER, GOLD, None
        else:
            fill, outline, dash = SLOT_NORMAL, SLOT_BORDER, None

        kw = dict(fill=fill, outline=outline, width=2, tags=tag)
        if dash:
            kw["dash"] = dash
        self.cv.create_rectangle(x + 1, y + 1, x2 - 1, y2 - 1, **kw)

        # Corner ticks
        d = 9
        for (px, py, sx, sy) in [(x+4, y+4, 1, 1), (x2-4, y2-4, -1, -1)]:
            self.cv.create_line(px, py, px+sx*d, py,        fill="#3a3060", tags=tag)
            self.cv.create_line(px, py, px,      py+sy*d,   fill="#3a3060", tags=tag)

        if self.slots[i] and not drag_src:
            self._draw_item(i, self.slots[i], tag)

    def _draw_item(self, i, item, tag):
        x, y = self._slot_xy(i)
        cx   = x + SLOT_SIZE // 2
        cy   = y + SLOT_SIZE // 2 - 2
        r    = SLOT_SIZE // 2 - 7

        self.cv.create_oval(cx-r, cy-r, cx+r, cy+r,
                            fill=RARITY_BG[item["rarity"]],
                            outline=RARITY_COLOR[item["rarity"]],
                            width=1, tags=tag)
        self.cv.create_text(cx, cy,
                            text=item["icon"],
                            font=("Segoe UI Emoji", 22),
                            fill=WHITE, tags=tag)

        qty = item.get("qty", 1)
        if qty > 1:
            qs  = str(qty)
            bx  = x + SLOT_SIZE - 5
            by  = y + SLOT_SIZE - 5
            pad = len(qs) * 6 + 3
            self.cv.create_rectangle(bx - pad, by - 13, bx + 2, by + 2,
                                     fill="#000000", outline="", tags=tag)
            self.cv.create_text(bx - len(qs)*3 + 1, by - 5,
                                text=qs,
                                font=("Georgia", 9, "bold"),
                                fill=GOLD2, tags=tag)

    def _update_hud(self):
        filled = sum(1 for s in self.slots if s)
        gold   = sum(s["value"] * s.get("qty", 1) for s in self.slots if s)
        self.lbl_items.config(text=f"Items:  {filled} / {TOTAL}")
        self.lbl_gold.config(text=f"💰  {gold:,} gold")

    # ── Mouse events ──────────────────────────────────────────────────────────
    def _on_motion(self, event):
        idx = self._slot_at(event.x, event.y)
        old = self.hover_idx
        if idx != old:
            self.hover_idx = idx
            if old >= 0:
                self._draw_slot(old, hover=False, drag_src=(old == self.drag_src))
            if idx >= 0:
                self._draw_slot(idx, hover=True,  drag_src=(idx == self.drag_src))

        if idx >= 0 and self.slots[idx] and idx != self.drag_src:
            rx = self.cv.winfo_rootx() + event.x
            ry = self.cv.winfo_rooty() + event.y
            self.tooltip.show(self.slots[idx], rx, ry)
        else:
            self.tooltip.hide()

    def _on_press(self, event):
        idx = self._slot_at(event.x, event.y)
        if idx >= 0 and self.slots[idx]:
            self.drag_src = idx
            self.tooltip.hide()
            self._draw_slot(idx, drag_src=True)

    def _on_release(self, event):
        if self.drag_src is None:
            return
        src = self.drag_src
        self.drag_src = None
        idx = self._slot_at(event.x, event.y)

        if idx >= 0 and idx != src:
            self.slots[src], self.slots[idx] = self.slots[idx], self.slots[src]
            self._draw_slot(src)
            self._draw_slot(idx)
            self._update_hud()
            self.refresh_cb()
        else:
            self._draw_slot(src)

    def _on_leave(self, event):
        self.tooltip.hide()
        if self.hover_idx >= 0:
            self._draw_slot(self.hover_idx,
                            drag_src=(self.hover_idx == self.drag_src))
            self.hover_idx = -1

    # ── Close & helpers ───────────────────────────────────────────────────────
    def _close(self):
        self.tooltip.hide()
        self.win.destroy()
        self.refresh_cb()

    def _center(self):
        self.win.update_idletasks()
        w  = self.win.winfo_width()
        h  = self.win.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.win.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    def is_alive(self):
        try:
            return bool(self.win.winfo_exists())
        except Exception:
            return False


# ─── Main Game Window ────────────────────────────────────────────────────────
class GameApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Shadow Realm")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.slots   = [None] * TOTAL
        self.inv_win = None
        self.star_t  = 0.0

        self._seed()
        self._build_ui()
        self._animate()

        self.root.bind("<b>", lambda e: self._toggle_bag())
        self.root.bind("<B>", lambda e: self._toggle_bag())

    def _seed(self):
        for i in random.sample(range(TOTAL), 14):
            item = dict(random.choice(ITEMS))
            item["qty"] = random.randint(2, 5) if item["stackable"] else 1
            self.slots[i] = item

    def _build_ui(self):
        W, H = 820, 540
        self.W, self.H = W, H

        self.cv = tk.Canvas(self.root, width=W, height=H,
                            bg=BG, highlightthickness=0)
        self.cv.pack()

        for gx in range(0, W, 80):
            self.cv.create_line(gx, 0, gx, H, fill="#1c1630", width=1)
        for gy in range(0, H, 80):
            self.cv.create_line(0, gy, W, gy, fill="#1c1630", width=1)

        self.star_data = [
            (random.randint(0, W), random.randint(0, H),
             random.uniform(0.4, 1.8),
             random.uniform(0, math.pi * 2),
             random.uniform(0.3, 1.2))
            for _ in range(150)
        ]
        self.star_ids = []
        for (x, y, r, *_) in self.star_data:
            sid = self.cv.create_oval(x-r, y-r, x+r, y+r, fill="#8888aa", outline="")
            self.star_ids.append(sid)

        self.cv.create_text(W//2, 34,
                            text="⚔   S H A D O W   R E A L M   ⚔",
                            font=("Georgia", 15, "bold"), fill="#3d2f60")

        self.cv.create_text(W//2, H - 18,
                            text="Click the bag  🎒  or press  [B]  to open your inventory",
                            font=("Georgia", 11), fill=GRAY)

        bx, by, bs = W - 90, H - 88, 64
        self.bag_rect = self.cv.create_rectangle(
            bx, by, bx+bs, by+bs,
            fill=PANEL2, outline=SLOT_BORDER, width=2, tags="bag")
        self.cv.create_text(bx+bs//2, by+bs//2 - 2,
                            text="🎒", font=("Segoe UI Emoji", 28), tags="bag")
        self.cv.create_text(bx+bs//2, by+bs+10,
                            text="[B]", font=("Georgia", 10), fill=GRAY, tags="bag")

        self.cv.tag_bind("bag", "<ButtonPress-1>", lambda e: self._toggle_bag())
        self.cv.tag_bind("bag", "<Enter>",  lambda e: self.cv.itemconfig(self.bag_rect, outline=GOLD))
        self.cv.tag_bind("bag", "<Leave>",  lambda e: self.cv.itemconfig(self.bag_rect, outline=SLOT_BORDER))

        self.count_id = self.cv.create_text(W-57, H-110,
                                             text="", font=("Georgia", 10, "bold"), fill=GOLD)
        self._refresh_count()

    def _animate(self):
        self.star_t += 0.04
        t = self.star_t
        for i, (x, y, r, phase, speed) in enumerate(self.star_data):
            v  = int(70 + 110 * (0.5 + 0.5 * math.sin(t * speed + phase)))
            vc = min(v + 25, 255)
            self.cv.itemconfig(self.star_ids[i], fill=f"#{v:02x}{v:02x}{vc:02x}")
        self.root.after(55, self._animate)

    def _toggle_bag(self):
        if self.inv_win and self.inv_win.is_alive():
            self.inv_win._close()
        else:
            self.inv_win = InventoryWindow(self.root, self.slots, self._refresh_count)

    def _refresh_count(self):
        filled = sum(1 for s in self.slots if s)
        self.cv.itemconfig(self.count_id, text=f"{filled}/32")

    def run(self):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw-820)//2}+{(sh-540)//2}")
        self.root.mainloop()


if __name__ == "__main__":
    GameApp().run()
