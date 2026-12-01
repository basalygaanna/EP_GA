import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

fig, ax = plt.subplots(figsize=(7.5, 17))
ax.set_xlim(-0.5, 11)
ax.set_ylim(-5, 22.5)
ax.axis('off')

def box(x, y, w, h, text, color='#ffffff', shape='rect', lw=1.2):
    if shape == 'rect':
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                           linewidth=lw, edgecolor='black', facecolor=color)
        ax.add_patch(p)
    elif shape == 'term':
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.45",
                           linewidth=lw, edgecolor='black', facecolor=color)
        ax.add_patch(p)
    elif shape == 'diamond':
        cx, cy = x + w/2, y + h/2
        pts = [(cx, y+h), (x+w, cy), (cx, y), (x, cy)]
        p = Polygon(pts, closed=True, linewidth=lw,
                    edgecolor='black', facecolor=color)
        ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=9)

def arrow(x1, y1, x2, y2, label='', label_pos=(0.5, 0.5)):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                 arrowstyle='-|>', mutation_scale=14,
                 linewidth=1.2, color='black'))
    if label:
        lx = x1 + (x2 - x1) * label_pos[0]
        ly = y1 + (y2 - y1) * label_pos[1]
        ax.text(lx, ly, label, fontsize=9, ha='center', va='center',
                color='black',
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none'))

# ---------- Блоки ----------
# шапка
box(3.5, 20.5, 4, 1.0, "Начало", color='#98e698', shape='term')
box(2.5, 18.5, 6, 1.4, "Инициализация\nпопуляции uniform\nв [−600, 600]")
box(2.5, 16.5, 6, 1.4, "Оценка целевой\nфункции Гриванка")
box(2.5, 14.5, 6, 1.3, "Сохранить\nлучшее решение")

# ромб
box(2.5, 11.7, 6, 2.4, "evaluations <\n10000?", shape='diamond', color='#f5d78a')

# левая ветвь (Да) — цикл
box(0.5,  9.0, 5.0, 1.3, "Элитизм\n2 лучших особи")
box(0.5,  7.0, 5.0, 1.3, "Турнирная селекция\nразмер = 3")
box(0.5,  5.0, 5.0, 1.3, "Арифметический\nкроссовер, p = 0.8")
box(0.5,  3.0, 5.0, 1.3, "Гауссовская мутация\np = 0.1, σ = 50")
box(0.5,  1.0, 5.0, 1.3, "Clipping в [−600, 600]")
box(0.5, -1.0, 5.0, 1.3, "Оценка новой\nпопуляции")

# правая ветвь (Нет)
box(7.0, 9.0, 3.5, 1.3, "Вернуть лучшее\nрешение")
box(7.0, 6.5, 3.5, 1.0, "Конец", color='#f4a3a3', shape='term')

# нижний блок (общий)
box(2.5, -3.5, 6.0, 1.3, "Обновить\nлучшее решение")

# ---------- Стрелки ----------
# вертикальный поток сверху
arrow(5.5, 20.5, 5.5, 19.8)
arrow(5.5, 18.5, 5.5, 17.8)
arrow(5.5, 16.5, 5.5, 15.8)
arrow(5.5, 14.5, 5.5, 14.1)

# ромб -> вниз (Да)
arrow(5.5, 11.7, 5.5, 10.3, label='Да', label_pos=(0.5, 0.4))

# цикл (по левой колонке)
arrow(3.0, 9.0, 3.0, 8.3)
arrow(3.0, 7.0, 3.0, 6.3)
arrow(3.0, 5.0, 3.0, 4.3)
arrow(3.0, 3.0, 3.0, 2.3)
arrow(3.0, 1.0, 3.0, 0.3)
arrow(3.0, -1.0, 3.0, -2.2)          # из "оценка" в "обновить"

# из "Обновить лучшее решение" — стрелка возврата налево и вверх к ромбу
arrow(2.5, -2.85, -0.3, -2.85)       # от левого края нижнего блока влево
arrow(-0.3, -2.85, -0.3, 12.9)       # вверх по левой стороне
arrow(-0.3, 12.9, 2.5, 12.9)         # вправо к левой вершине ромба

# из ромба вправо (Нет)
arrow(8.5, 12.9, 8.75, 12.9)
arrow(8.75, 12.9, 8.75, 10.3, label='Нет', label_pos=(0.5, 0.5))

# "Вернуть лучшее решение" -> "Конец"
arrow(8.75, 9.0, 8.75, 7.5)

plt.tight_layout()
plt.savefig("block_scheme.png", dpi=150, bbox_inches='tight')
plt.show()
print("Готово: block_scheme.png")