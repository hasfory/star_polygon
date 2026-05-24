#варіанти запуску:
#python star_polygon.py - автоматична генерація 7 рандомних точок
#python star_polygon.py -n q - автоматична генерація q рандомних точок
#python star_polygon.py -f points.txt - читає координати з файлу points.txt
import argparse
import math
import random
import sys
import time
from itertools import permutations

import matplotlib.pyplot as plt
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
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    return cx, cy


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


def read_points_from_file(path):
    pts = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.replace(",", " ").split()
            if len(parts) >= 2:
                pts.append((float(parts[0]), float(parts[1])))
    return pts


def generate_random_points(n, lo=-10, hi=10):
    pts = set()
    while len(pts) < n:
        x = round(random.uniform(lo, hi), 3)
        y = round(random.uniform(lo, hi), 3)
        pts.add((x, y))
    return list(pts)


def plot_result(pts, poly, area, center, use_exact, skip, elapsed):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor("#0d1117")

    titles = ["Вхідні точки", f"Зірковий многокутник (площа ≈ {area:.4f})"]
    for ax, title in zip(axes, titles):
        ax.set_facecolor("#161b22")
        ax.set_title(title, color="#e6edf3", fontsize=13, pad=10)
        ax.tick_params(colors="#8b949e")
        for spine in ax.spines.values():
            spine.set_edgecolor("#30363d")
        ax.grid(color="#21262d", linewidth=0.5)

    xs, ys = zip(*pts)
    axes[0].scatter(xs, ys, color="#58a6ff", s=80, zorder=5,
                    edgecolors="#e6edf3", linewidths=0.5)
    for i, (x, y) in enumerate(pts):
        axes[0].annotate(f"P{i}", (x, y), textcoords="offset points",
                         xytext=(6, 4), fontsize=7, color="#8b949e")
    axes[0].set_aspect("equal", "box")

    poly_closed = poly + [poly[0]]
    px, py = zip(*poly_closed)
    axes[1].plot(px, py, color="#f78166", linewidth=1.8, zorder=3)
    axes[1].scatter(*zip(*poly), color="#ffa657", s=100, zorder=6,
                    edgecolors="#e6edf3", linewidths=0.6)
    for i, (x, y) in enumerate(poly):
        axes[1].annotate(f"P{i}", (x, y), textcoords="offset points",
                         xytext=(6, 4), fontsize=7, color="#8b949e")
    axes[1].scatter(*center, color="#3fb950", s=120, marker="*", zorder=7,
                    label=f"Центр ({center[0]:.2f}, {center[1]:.2f})")
    axes[1].legend(fontsize=8, facecolor="#21262d", edgecolor="#30363d",
                   labelcolor="#e6edf3", loc="upper right")
    poly_arr = np.array(poly_closed)
    axes[1].fill(poly_arr[:, 0], poly_arr[:, 1],
                 alpha=0.15, color="#58a6ff", zorder=1)
    axes[1].set_aspect("equal", "box")

    method = "Точний перебір" if use_exact else f"Евристика (skip={skip})"
    fig.suptitle(
        f"N={len(pts)} точок  |  Метод: {method}  |  Площа={area:.4f}  |  Час={elapsed:.4f} с",
        color="#8b949e", fontsize=10, y=0.02
    )
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.show()


def parse_args():
    p = argparse.ArgumentParser(description="Найменший охоплюючий зірковий многокутник")
    p.add_argument("-f", "--file", metavar="FILE",
                   help="Шлях до файлу з точками")
    p.add_argument("-n", "--count", type=int, default=7,
                   help="Кількість точок для автогенерації (default: 7)")
    p.add_argument("--exact-limit", type=int, default=8,
                   help="Максимальне N для точного перебору (default: 8)")
    p.add_argument("--no-plot", action="store_true",
                   help="Не показувати графік")
    return p.parse_args()


def main():
    args = parse_args()

    if args.file:
        print(f"[INFO] Читання точок із файлу: {args.file}")
        pts = read_points_from_file(args.file)
        if len(pts) < 3:
            sys.exit("[ПОМИЛКА] Потрібно мінімум 3 точки.")
        print(f"[INFO] Завантажено {len(pts)} точок.")
    else:
        n = max(3, args.count)
        print(f"[INFO] Автоматична генерація {n} випадкових точок.")
        pts = generate_random_points(n)

    print("\nВхідні точки:")
    for i, (x, y) in enumerate(pts):
        print(f"  P{i}: ({x:.3f}, {y:.3f})")

    n = len(pts)
    use_exact = (n <= args.exact_limit)
    t0 = time.perf_counter()

    if use_exact:
        print(f"\n[Алгоритм] Точний перебір (N={n} ≤ {args.exact_limit})…")
        poly, area = minimum_star_polygon_exact(pts)
        if poly is None:
            print("[ПОПЕРЕДЖЕННЯ] Не знайдено зіркового — перехід до евристики.")
            poly, area, center, skip = minimum_star_polygon_heuristic(pts)
            use_exact = False
        else:
            center = centroid(pts)
            skip = 1
    else:
        print(f"\n[Алгоритм] Евристика (N={n} > {args.exact_limit})…")
        poly, area, center, skip = minimum_star_polygon_heuristic(pts)

    elapsed = time.perf_counter() - t0

    method = "Точний перебір" if use_exact else f"Евристика (skip={skip})"
    print(f"\nРезультат:")
    print(f"  Метод  : {method}")
    print(f"  Площа  : {area:.6f}")
    print(f"  Час    : {elapsed:.6f} с")
    print(f"  Вершини:")
    for i, (x, y) in enumerate(poly):
        print(f"    {i+1}. ({x:.3f}, {y:.3f})")
    print(f"  Зірковий (є самоперетин): {'ТАК' if is_star_polygon(poly) else 'НІ'}")

    with open("result.txt", "w", encoding="utf-8") as f:
        f.write("Найменший охоплюючий зірковий многокутник\n")
        f.write("=" * 50 + "\n")
        f.write(f"N точок : {n}\n")
        f.write(f"Метод   : {method}\n")
        f.write(f"Площа   : {area:.6f}\n")
        f.write(f"Час     : {elapsed:.6f} с\n\n")
        f.write("Порядок вершин:\n")
        for i, (x, y) in enumerate(poly):
            f.write(f"  {i+1}. ({x:.3f}, {y:.3f})\n")
    print(f"\nРезультат збережено у 'result.txt'")

    if not args.no_plot:
        plot_result(pts, poly, area, center, use_exact, skip, elapsed)

if __name__ == "__main__":
    main()