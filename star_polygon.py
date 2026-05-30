import math
import random
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from itertools import permutations
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np

def polygon_area(pts):
    n = len(pts)
    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        area += pts[i][0] * pts[j][1]
        area -= pts[j][0] * pts[i][1]
    return abs(area) / 2.0

def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def segments_intersect(p1, p2, p3, p4):
    d1 = cross(p3, p4, p1)
    d2 = cross(p3, p4, p2)
    d3 = cross(p1, p2, p3)
    d4 = cross(p1, p2, p4)
    if ((d1 > 0 < d2) or (d1 < 0 > d2)) and \
       ((d3 > 0 < d4) or (d3 < 0 > d4)):
        return True
    return False

def is_star_polygon(pts):
    n = len(pts)
    edges = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if segments_intersect(edges[i][0], edges[i][1],
                                  edges[j][0], edges[j][1]):
                return True
    return False

def centroid(pts):
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)

def angle_from(center, pt):
    return math.atan2(pt[1] - center[1], pt[0] - center[0])

def minimum_star_polygon_exact(pts):
    best_area = math.inf
    best_poly = None
    fixed = pts[0]
    rest = pts[1:]
    for perm in permutations(rest):
        order = [fixed] + list(perm)
        if is_star_polygon(order):
            area = polygon_area(order)
            if area < best_area:
                best_area = area
                best_poly = list(order)
    return best_poly, best_area

def minimum_star_polygon_heuristic(pts):
    n = len(pts)
    best_area = math.inf
    best_poly = None
    best_center = None
    best_skip = 1

    for center in list(pts) + [centroid(pts)]:
        sorted_pts = sorted(pts, key=lambda p: angle_from(center, p))
        for skip in range(1, max(2, n // 2 + 1)):
            order = []
            idx = 0
            for _ in range(n):
                order.append(sorted_pts[idx])
                idx = (idx + skip) % n
            if len(set(map(tuple, order))) < n:
                continue
            area = polygon_area(order)
            if area < best_area:
                best_area = area
                best_poly = order
                best_center = center
                best_skip = skip

    return best_poly, best_area, best_center, best_skip

def run_algorithm(pts, exact_limit=8):
    n = len(pts)
    t0 = time.perf_counter()
    if n <= exact_limit:
        poly, area = minimum_star_polygon_exact(pts)
        if poly is None:
            poly, area, center, skip = minimum_star_polygon_heuristic(pts)
            use_exact = False
        else:
            center = centroid(pts)
            skip = 1
            use_exact = True
    else:
        poly, area, center, skip = minimum_star_polygon_heuristic(pts)
        use_exact = False
    elapsed = time.perf_counter() - t0
    return poly, area, center, skip, use_exact, elapsed

#візуалізація
BG       = "#1e1e2e"
BG2      = "#313244"
BG3      = "#45475a"
FG       = "#cdd6f4"
FG2      = "#a6adc8"
FG3      = "#6c7086"
BLUE     = "#89b4fa"
GREEN    = "#a6e3a1"
RED      = "#f38ba8"
PEACH    = "#fab387"
LAVENDER = "#cba6f7"
TEAL     = "#89dceb"

FONT        = ("Segoe UI", 18)
FONT_BOLD   = ("Segoe UI", 18, "bold")
FONT_SMALL  = ("Segoe UI", 16)
FONT_LABEL  = ("Segoe UI", 14, "bold")
FONT_MONO   = ("Consolas", 15)

class StarPolygonApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Найменший охоплюючий зірковий многокутник")
        self.root.configure(bg=BG)
        self.root.state("zoomed")

        self.points = []
        self.result = None
        self.click_mode = False

        self._build_ui()

    def _build_ui(self):
        ctrl = tk.Frame(self.root, bg=BG, width=480)
        ctrl.pack(side=tk.LEFT, fill=tk.Y, padx=14, pady=14)
        ctrl.pack_propagate(False)

        tk.Label(ctrl, text="⬡  Зірковий многокутник",
                 bg=BG, fg=FG, font=("Segoe UI", 20, "bold")).pack(pady=(10, 20))

        self._section(ctrl, "Генерація точок")
        row = tk.Frame(ctrl, bg=BG)
        row.pack(fill=tk.X, pady=6)
        tk.Label(row, text="Кількість точок:", bg=BG, fg=FG2, font=FONT).pack(side=tk.LEFT)
        self.n_var = tk.IntVar(value=7)
        tk.Spinbox(row, from_=3, to=50, textvariable=self.n_var,
                   width=5, font=FONT, bg=BG2, fg=FG,
                   buttonbackground=BG3, relief=tk.FLAT).pack(side=tk.RIGHT)
        self._btn(ctrl, "🎲  Згенерувати випадково", self._generate, BLUE)

        self._section(ctrl, "Вибір точок мишею")
        self.click_btn = self._btn(ctrl, "🖱  Вибирати точки мишею", self._toggle_click_mode, GREEN)
        self.click_label = tk.Label(ctrl, text="", bg=BG, fg=RED,
                                    font=("Segoe UI", 15, "italic"), wraplength=450, justify=tk.LEFT)
        self.click_label.pack(anchor=tk.W)
        self._btn(ctrl, "🗑  Очистити всі точки", self._clear_points, RED)

        self._section(ctrl, "Файл")
        self._btn(ctrl, "📂  Завантажити з файлу", self._load_file, PEACH)
        self._btn(ctrl, "💾  Зберегти точки у файл", self._save_points, TEAL)

        self.exact_var = tk.IntVar(value=8)
        self._section(ctrl, "Алгоритм")
        self._btn(ctrl, "▶ Виконати алгоритм", self._run, LAVENDER, big=True)
        self._btn(ctrl, "💾 Зберегти результат", self._save_result, TEAL)

        self._section(ctrl, "Результат")
        self.result_text = tk.Text(ctrl, height=12, bg=BG2, fg=FG,
                                   font=FONT_MONO, relief=tk.FLAT,
                                   state=tk.DISABLED, wrap=tk.WORD)
        self.result_text.pack(fill=tk.X, pady=4)

        plot_frame = tk.Frame(self.root, bg=BG)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 14), pady=14)

        self.fig, self.ax = plt.subplots(figsize=(10, 7))
        self.fig.patch.set_facecolor(BG)
        self._style_ax(self.ax)

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        toolbar_frame = tk.Frame(plot_frame, bg=BG)
        toolbar_frame.pack(fill=tk.X)
        NavigationToolbar2Tk(self.canvas, toolbar_frame)

        self.canvas.mpl_connect("button_press_event", self._on_click)
        self._draw_empty()

    def _style_ax(self, ax):
        ax.set_facecolor("#181825")
        ax.tick_params(colors=FG3, labelsize=11)
        for spine in ax.spines.values():
            spine.set_edgecolor(BG2)
        ax.grid(color=BG2, linewidth=0.6)

    def _section(self, parent, text):
        tk.Label(parent, text=text.upper(), bg=BG, fg=FG3,
                 font=FONT_LABEL).pack(anchor=tk.W, pady=(18, 2))
        tk.Frame(parent, bg=BG3, height=2).pack(fill=tk.X, pady=(0, 8))

    def _btn(self, parent, text, cmd, color, big=False):
        f = ("Segoe UI", 18, "bold") if big else FONT
        b = tk.Button(parent, text=text, command=cmd,
                      bg=BG2, fg=color, activebackground=BG3,
                      activeforeground=color, relief=tk.FLAT,
                      font=f, cursor="hand2", pady=10)
        b.pack(fill=tk.X, pady=3)
        return b

    def _generate(self):
        n = self.n_var.get()
        pts = set()
        while len(pts) < n:
            x = round(random.uniform(-10, 10), 3)
            y = round(random.uniform(-10, 10), 3)
            pts.add((x, y))
        self.points = list(pts)
        self.result = None
        self._redraw()
        self._log(f"Згенеровано {n} випадкових точок.")

    def _toggle_click_mode(self):
        self.click_mode = not self.click_mode
        if self.click_mode:
            self.click_btn.config(fg=GREEN, bg=BG3)
            self.click_label.config(
                text="Клікайте на графіку щоб додавати точки.\nПравий клік — видалити останню.")
        else:
            self.click_btn.config(fg=GREEN, bg=BG2)
            self.click_label.config(text="")

    def _on_click(self, event):
        if not self.click_mode or event.inaxes != self.ax:
            return
        if event.button == 1:
            x = round(event.xdata, 3)
            y = round(event.ydata, 3)
            if (x, y) not in self.points:
                self.points.append((x, y))
                self.result = None
                self._redraw()
                self._log(f"Додано точку ({x}, {y}). Всього: {len(self.points)}")
        elif event.button == 3 and self.points:
            removed = self.points.pop()
            self.result = None
            self._redraw()
            self._log(f"Видалено точку ({removed[0]}, {removed[1]})")

    def _clear_points(self):
        self.points = []
        self.result = None
        self._draw_empty()
        self._log("Точки очищено.")

    def _load_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All", "*.*")])
        if not path:
            return
        pts = []
        try:
            with open(path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.replace(",", " ").split()
                    if len(parts) >= 2:
                        pts.append((float(parts[0]), float(parts[1])))
        except Exception as e:
            messagebox.showerror("Помилка", str(e))
            return
        if len(pts) < 3:
            messagebox.showwarning("Увага", "Потрібно мінімум 3 точки!")
            return
        self.points = pts
        self.result = None
        self._redraw()
        self._log(f"Завантажено {len(pts)} точок з файлу.")

    def _save_points(self):
        if not self.points:
            messagebox.showwarning("Увага", "Немає точок для збереження.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Точки зіркового многокутника\n")
            for x, y in self.points:
                f.write(f"{x} {y}\n")
        self._log(f"Точки збережено.")

    def _run(self):
        if len(self.points) < 3:
            messagebox.showwarning("Увага", "Потрібно мінімум 3 точки!")
            return
        poly, area, center, skip, use_exact, elapsed = run_algorithm(
            self.points, self.exact_var.get())
        self.result = (poly, area, center, skip, use_exact, elapsed)
        self._redraw()

        method = "Точний перебір" if use_exact else f"Евристика (skip={skip})"
        star = is_star_polygon(poly)
        info = (f"Метод:    {method}\n"
                f"Площа:    {area:.6f}\n"
                f"Час:      {elapsed:.6f} с\n"
                f"Зірковий: {'ТАК' if star else 'НІ'}\n\n"
                f"Порядок вершин:\n")
        for i, (x, y) in enumerate(poly):
            info += f"  {i+1}. ({x:.3f}, {y:.3f})\n"
        self._log(info)

    def _save_result(self):
        if not self.result:
            messagebox.showwarning("Увага", "Спочатку виконайте алгоритм.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not path:
            return
        poly, area, center, skip, use_exact, elapsed = self.result
        method = "Точний перебір" if use_exact else f"Евристика (skip={skip})"
        with open(path, "w", encoding="utf-8") as f:
            f.write("Найменший охоплюючий зірковий многокутник\n")
            f.write("=" * 50 + "\n")
            f.write(f"N точок : {len(self.points)}\n")
            f.write(f"Метод   : {method}\n")
            f.write(f"Площа   : {area:.6f}\n")
            f.write(f"Час     : {elapsed:.6f} с\n\n")
            f.write("Порядок вершин:\n")
            for i, (x, y) in enumerate(poly):
                f.write(f"  {i+1}. ({x:.3f}, {y:.3f})\n")
        self._log("Результат збережено.")

    def _draw_empty(self):
        self.ax.cla()
        self._style_ax(self.ax)
        self.ax.set_title("Графік", color=FG, fontsize=14)
        self.ax.set_xlim(-12, 12)
        self.ax.set_ylim(-12, 12)
        self.ax.set_aspect("equal", "box")
        self.fig.tight_layout()
        self.canvas.draw()

    def _redraw(self):
        self.ax.cla()
        self._style_ax(self.ax)

        if self.result:
            poly, area, center, skip, use_exact, elapsed = self.result
            method = "Точний перебір" if use_exact else f"Евристика (skip={skip})"
            self.ax.set_title(
                f"Зірковий многокутник  |  площа ≈ {area:.4f}  |  {method}",
                color=FG, fontsize=14)

            poly_closed = poly + [poly[0]]
            px, py = zip(*poly_closed)
            self.ax.plot(px, py, color=RED, linewidth=2.2, zorder=3)
            arr = np.array(poly_closed)
            self.ax.fill(arr[:, 0], arr[:, 1], alpha=0.12, color=BLUE, zorder=1)

            self.ax.scatter(*zip(*poly), color=PEACH, s=110, zorder=6,
                            edgecolors=FG, linewidths=0.7)
            for i, (x, y) in enumerate(poly):
                self.ax.annotate(f"P{i}", (x, y), textcoords="offset points",
                                 xytext=(7, 5), fontsize=11, color=FG2)

            self.ax.scatter(*center, color=GREEN, s=160, marker="*", zorder=7,
                            label=f"Центр ({center[0]:.2f}, {center[1]:.2f})")
            self.ax.legend(fontsize=11, facecolor=BG2, edgecolor=BG3,
                           labelcolor=FG, loc="upper right")

            xs, ys = zip(*poly)
        else:
            self.ax.set_title(
                f"Вхідні точки  ({len(self.points)} шт.)  —  клік = додати",
                color=FG, fontsize=14)

            if self.points:
                xs, ys = zip(*self.points)
                self.ax.scatter(xs, ys, color=BLUE, s=90, zorder=5,
                                edgecolors=FG, linewidths=0.5)
                for i, (x, y) in enumerate(self.points):
                    self.ax.annotate(f"P{i}", (x, y), textcoords="offset points",
                                     xytext=(7, 5), fontsize=11, color=FG2)
            else:
                self.ax.set_xlim(-12, 12)
                self.ax.set_ylim(-12, 12)
                self.ax.set_aspect("equal", "box")
                self.fig.tight_layout()
                self.canvas.draw()
                return

        margin = max(2, (max(xs) - min(xs)) * 0.15, (max(ys) - min(ys)) * 0.15)
        self.ax.set_xlim(min(xs) - margin, max(xs) + margin)
        self.ax.set_ylim(min(ys) - margin, max(ys) + margin)
        self.ax.set_aspect("equal", "box")
        self.fig.tight_layout()
        self.canvas.draw()

    def _log(self, text):
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, text)
        self.result_text.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = StarPolygonApp(root)
    root.mainloop()