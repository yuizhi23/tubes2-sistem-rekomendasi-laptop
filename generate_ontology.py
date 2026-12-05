"""
Skrip untuk menggambar diagram ontologi domain rekomendasi laptop
dan menyimpannya sebagai file ontology.png.

Menggunakan matplotlib (tanpa library graph eksternal).
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_node(ax, x, y, text, facecolor, edgecolor, width=1.9, height=0.62, fontsize=9.5, fontweight="bold"):
    """Menggambar node berbentuk kotak membulat dengan teks di tengah."""
    box = FancyBboxPatch(
        (x - width / 2, y - height / 2),
        width,
        height,
        boxstyle="round,pad=0.06,rounding_size=0.14",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=1.6,
        zorder=3,
    )
    ax.add_patch(box)
    ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight=fontweight,
        color="#1A202C",
        zorder=4,
    )


def draw_edge(ax, start, end, label="", color="#4A5568", linestyle="-", rad=0.0, label_pos=0.5, label_offset=(0, 0)):
    """Menggambar panah berarah antar-node beserta label relasinya."""
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>,head_length=6,head_width=3.5",
        connectionstyle=f"arc3,rad={rad}",
        color=color,
        linestyle=linestyle,
        linewidth=1.35,
        zorder=2,
    )
    ax.add_patch(arrow)
    if label:
        mx = start[0] + (end[0] - start[0]) * label_pos + label_offset[0]
        my = start[1] + (end[1] - start[1]) * label_pos + label_offset[1]
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            fontsize=7.8,
            color=color,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.92),
            zorder=5,
        )


def build_ontology_diagram(output_path="ontology.png"):
    fig, ax = plt.subplots(figsize=(15.8, 9.8), dpi=220)
    ax.set_xlim(0, 15.8)
    ax.set_ylim(0, 10.2)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Judul diagram
    ax.text(
        7.9,
        9.75,
        "Diagram Ontologi Sistem Rekomendasi Laptop",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#1A365D",
    )
    ax.text(
        7.9,
        9.38,
        "Representasi Pengetahuan: Kelas (subClassOf), Kesesuaian (cocokDengan), Kebutuhan (membutuhkan), & Atribut (memilikiAtribut)",
        ha="center",
        va="center",
        fontsize=9.5,
        color="#4A5568",
    )

    # Palet warna node
    c_root = ("#BEE3F8", "#2B6CB0")
    c_main = ("#90CDF4", "#2C5282")
    c_sub = ("#EBF8FF", "#3182CE")
    c_use = ("#C6F6D5", "#2F855A")
    c_need = ("#FEFCBF", "#B7791F")
    c_attr = ("#E9D8FD", "#6B46C1")

    # 1. Node Produk & Laptop
    pos_produk = (5.4, 8.65)
    pos_laptop = (5.4, 7.05)
    draw_node(ax, *pos_produk, "Produk", *c_root, width=1.8, height=0.58, fontsize=10.5)
    draw_node(ax, *pos_laptop, "Laptop", *c_main, width=1.9, height=0.60, fontsize=10.5)
    draw_edge(ax, (5.4, 7.39), (5.4, 8.31), "subClassOf", color="#2B6CB0", label_offset=(0.62, 0))

    # 2. Panel Atribut Laptop (memilikiAtribut) di kanan atas
    attr_box = FancyBboxPatch(
        (9.6, 6.2),
        5.65,
        2.75,
        boxstyle="round,pad=0.1,rounding_size=0.18",
        facecolor="#FAF5FF",
        edgecolor="#B794F4",
        linestyle="--",
        linewidth=1.2,
        zorder=1,
    )
    ax.add_patch(attr_box)
    ax.text(12.42, 8.75, "Atribut Kelas Laptop", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#553C9A")

    attrs = ["Merek", "Harga", "CPU", "RAM", "SSD", "GPU", "Berat", "Baterai"]
    attr_coords = [
        (11.0, 8.2), (13.85, 8.2),
        (11.0, 7.6), (13.85, 7.6),
        (11.0, 7.0), (13.85, 7.0),
        (11.0, 6.45), (13.85, 6.45),
    ]
    for name, (ax_x, ax_y) in zip(attrs, attr_coords):
        draw_node(ax, ax_x, ax_y, name, *c_attr, width=1.75, height=0.42, fontsize=8.8, fontweight="bold")

    draw_edge(
        ax,
        (6.42, 7.05),
        (9.55, 7.45),
        "memilikiAtribut",
        color="#6B46C1",
        linestyle="-.",
        label_pos=0.52,
        label_offset=(0, 0.25),
    )

    # 3. Subkelas Laptop (disusun planar agar panah tidak bersilangan)
    sub_x = [1.5, 4.25, 7.0, 9.75, 12.5]
    sub_names = ["LaptopProgrammer", "LaptopGaming", "LaptopKreator", "LaptopKerja", "LaptopPelajar"]
    sub_y = 5.05
    for x, name in zip(sub_x, sub_names):
        draw_node(ax, x, sub_y, name, *c_sub, width=2.15, height=0.58, fontsize=9.2)
        target_x = pos_laptop[0] + (x - pos_laptop[0]) * 0.12
        draw_edge(
            ax,
            (x, sub_y + 0.34),
            (target_x, pos_laptop[1] - 0.34),
            "subClassOf" if x in (1.5, 7.0) else "",
            color="#2B6CB0",
            label_pos=0.45,
        )

    # 4. Kebutuhan Pengguna (cocokDengan -> subkelas)
    use_names = ["Programming", "Gaming", "DesainVideo", "Kantor", "Pelajar"]
    use_y = 3.15
    for x, name in zip(sub_x, use_names):
        draw_node(ax, x, use_y, name, *c_use, width=1.9, height=0.56, fontsize=9.5)
        draw_edge(ax, (x, use_y + 0.33), (x, sub_y - 0.34), "cocokDengan", color="#2F855A")

    # 5. Kebutuhan Teknis (membutuhkan) dengan jarak merata tanpa tumpang tindih
    needs = [
        ("CPU_Kencang", 1.35),
        ("RAM_Besar", 3.65),
        ("GPU_Dedicated", 5.95),
        ("SSD_Besar", 8.25),
        ("Baterai_Awet", 10.55),
        ("Portabel", 12.85),
    ]
    need_y = 1.25
    for name, x in needs:
        draw_node(ax, x, need_y, name, *c_need, width=1.68, height=0.54, fontsize=8.6)

    # Relasi membutuhkan (planar, tanpa garis bersilangan)
    need_edges = [
        ((1.5, use_y - 0.32), (1.35, need_y + 0.32), "membutuhkan"),
        ((1.5, use_y - 0.32), (3.35, need_y + 0.32), ""),
        ((4.25, use_y - 0.32), (3.85, need_y + 0.32), "membutuhkan"),
        ((4.25, use_y - 0.32), (5.7, need_y + 0.32), ""),
        ((7.0, use_y - 0.32), (6.2, need_y + 0.32), "membutuhkan"),
        ((7.0, use_y - 0.32), (8.25, need_y + 0.32), ""),
        ((9.75, use_y - 0.32), (10.55, need_y + 0.32), "membutuhkan"),
        ((12.5, use_y - 0.32), (12.85, need_y + 0.32), "membutuhkan"),
    ]
    for s_pt, e_pt, lbl in need_edges:
        draw_edge(ax, s_pt, e_pt, lbl, color="#B7791F", linestyle="--", label_pos=0.50)

    # Legenda di bagian bawah
    legend_items = [
        ("Kelas Produk/Laptop", c_main[0], c_main[1]),
        ("Subkelas Laptop", c_sub[0], c_sub[1]),
        ("Kebutuhan Pengguna", c_use[0], c_use[1]),
        ("Spesifikasi Teknis", c_need[0], c_need[1]),
        ("Atribut Produk", c_attr[0], c_attr[1]),
    ]
    lx = 1.15
    for label, fc, ec in legend_items:
        patch = FancyBboxPatch((lx, 0.25), 0.32, 0.24, boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec, linewidth=1.2)
        ax.add_patch(patch)
        ax.text(lx + 0.44, 0.37, label, va="center", ha="left", fontsize=8.5, color="#2D3748")
        lx += 2.8

    plt.tight_layout(pad=0.4)
    plt.savefig(output_path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Diagram ontologi berhasil disimpan ke {output_path}")


if __name__ == "__main__":
    build_ontology_diagram()
