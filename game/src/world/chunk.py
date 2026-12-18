"""Pembuatan mesh 3D low-poly per chunk (tanah, air, dan prop gabungan)."""

from typing import List, Tuple

from ursina import Color, Entity, Mesh, Vec3, destroy
from ursina.shaders import basic_lighting_shader

import config
from src.world.generator import WorldGenerator


def _append_triangle(
    verts: List[Vec3],
    norms: List[Vec3],
    cols: List[Color],
    a: Vec3,
    b: Vec3,
    c: Vec3,
    rgba: Tuple[float, float, float, float],
    force_up: bool = False,
) -> None:
    """Menambahkan satu segitiga flat-shaded dengan normal yang tepat."""
    normal = (b - a).cross(c - a)
    if normal.length() == 0:
        return
    normal.normalize()
    if force_up and normal.y < 0:
        b, c = c, b
        normal = -normal

    col = Color(*rgba)
    verts.extend((a, b, c))
    norms.extend((normal, normal, normal))
    cols.extend((col, col, col))


def _append_box(
    verts: List[Vec3],
    norms: List[Vec3],
    cols: List[Color],
    center: Vec3,
    size: Vec3,
    rgba: Tuple[float, float, float, float],
) -> None:
    """Menambahkan kubus/balok low-poly ke buffer mesh."""
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    cx, cy, cz = center.x, center.y, center.z

    p000 = Vec3(cx - hx, cy - hy, cz - hz)
    p100 = Vec3(cx + hx, cy - hy, cz - hz)
    p110 = Vec3(cx + hx, cy + hy, cz - hz)
    p010 = Vec3(cx - hx, cy + hy, cz - hz)
    p001 = Vec3(cx - hx, cy - hy, cz + hz)
    p101 = Vec3(cx + hx, cy - hy, cz + hz)
    p111 = Vec3(cx + hx, cy + hy, cz + hz)
    p011 = Vec3(cx - hx, cy + hy, cz + hz)

    faces = [
        (p010, p011, p111, p110),  # atas
        (p000, p100, p101, p001),  # bawah
        (p001, p101, p111, p011),  # depan (+z)
        (p100, p000, p010, p110),  # belakang (-z)
        (p101, p100, p110, p111),  # kanan (+x)
        (p000, p001, p011, p010),  # kiri (-x)
    ]
    for a, b, c, d in faces:
        _append_triangle(verts, norms, cols, a, b, c, rgba)
        _append_triangle(verts, norms, cols, a, c, d, rgba)


def _append_pyramid(
    verts: List[Vec3],
    norms: List[Vec3],
    cols: List[Color],
    base_center: Vec3,
    radius: float,
    height: float,
    rgba: Tuple[float, float, float, float],
) -> None:
    """Menambahkan piramida 4-sisi low-poly (daun pohon cemara/hutan)."""
    cx, cy, cz = base_center.x, base_center.y, base_center.z
    apex = Vec3(cx, cy + height, cz)
    b0 = Vec3(cx - radius, cy, cz - radius)
    b1 = Vec3(cx + radius, cy, cz - radius)
    b2 = Vec3(cx + radius, cy, cz + radius)
    b3 = Vec3(cx - radius, cy, cz + radius)

    _append_triangle(verts, norms, cols, b1, b0, apex, rgba)
    _append_triangle(verts, norms, cols, b2, b1, apex, rgba)
    _append_triangle(verts, norms, cols, b3, b2, apex, rgba)
    _append_triangle(verts, norms, cols, b0, b3, apex, rgba)


class TerrainChunk:
    """Satu chunk dunia 3D berukuran CHUNK_SIZE x CHUNK_SIZE sel."""

    def __init__(self, cx: int, cz: int, generator: WorldGenerator) -> None:
        self.cx = cx
        self.cz = cz
        self.generator = generator
        self.entities: List[Entity] = []
        self._build()

    def _build(self) -> None:
        size = config.CHUNK_SIZE
        scale = config.TILE_SCALE
        origin_gx = self.cx * size
        origin_gz = self.cz * size

        # Precompute grid heights (size + 1) x (size + 1)
        heights = [
            [
                self.generator.get_height((origin_gx + ix) * scale, (origin_gz + iz) * scale)
                for iz in range(size + 1)
            ]
            for ix in range(size + 1)
        ]

        t_verts: List[Vec3] = []
        t_norms: List[Vec3] = []
        t_cols: List[Color] = []

        p_verts: List[Vec3] = []
        p_norms: List[Vec3] = []
        p_cols: List[Color] = []

        has_water = False

        for ix in range(size):
            for iz in range(size):
                gx = origin_gx + ix
                gz = origin_gz + iz
                wx0 = gx * scale
                wz0 = gz * scale
                wx1 = (gx + 1) * scale
                wz1 = (gz + 1) * scale

                h00 = heights[ix][iz]
                h10 = heights[ix + 1][iz]
                h01 = heights[ix][iz + 1]
                h11 = heights[ix + 1][iz + 1]

                if min(h00, h10, h01, h11) < config.WATER_LEVEL:
                    has_water = True

                avg_h = (h00 + h10 + h01 + h11) * 0.25
                biome = self.generator.get_biome((wx0 + wx1) * 0.5, (wz0 + wz1) * 0.5, avg_h)
                rgba = self.generator.get_face_color(biome, gx, gz)

                v00 = Vec3(wx0, h00, wz0)
                v10 = Vec3(wx1, h10, wz0)
                v01 = Vec3(wx0, h01, wz1)
                v11 = Vec3(wx1, h11, wz1)

                # Dua segitiga low-poly per sel
                _append_triangle(t_verts, t_norms, t_cols, v00, v01, v10, rgba, force_up=True)
                _append_triangle(t_verts, t_norms, t_cols, v10, v01, v11, rgba, force_up=True)

                # Tambahkan prop low-poly (pohon, batu, reruntuhan)
                prop = self.generator.get_prop_type(gx, gz, biome)
                if prop:
                    px = (wx0 + wx1) * 0.5
                    pz = (wz0 + wz1) * 0.5
                    self._add_prop(p_verts, p_norms, p_cols, prop, Vec3(px, avg_h, pz), gx, gz)

        terrain_mesh = Mesh(vertices=t_verts, normals=t_norms, colors=t_cols, mode="triangle")
        terrain_entity = Entity(model=terrain_mesh, shader=basic_lighting_shader)
        self.entities.append(terrain_entity)

        if p_verts:
            props_mesh = Mesh(vertices=p_verts, normals=p_norms, colors=p_cols, mode="triangle")
            props_entity = Entity(model=props_mesh, shader=basic_lighting_shader)
            self.entities.append(props_entity)

        if has_water:
            chunk_world_size = size * scale
            water_entity = Entity(
                model="plane",
                scale=(chunk_world_size, 1, chunk_world_size),
                position=(
                    origin_gx * scale + chunk_world_size * 0.5,
                    config.WATER_LEVEL,
                    origin_gz * scale + chunk_world_size * 0.5,
                ),
                color=Color(0.12, 0.48, 0.78, 0.72),
            )
            self.entities.append(water_entity)

    def _add_prop(
        self,
        verts: List[Vec3],
        norms: List[Vec3],
        cols: List[Color],
        prop: str,
        pos: Vec3,
        gx: int,
        gz: int,
    ) -> None:
        scale_var = 0.85 + self.generator.get_tile_hash(gx + 19, gz + 31) * 0.45

        if prop == "tree":
            trunk_h = 2.0 * scale_var
            _append_box(
                verts, norms, cols,
                Vec3(pos.x, pos.y + trunk_h * 0.5, pos.z),
                Vec3(0.45, trunk_h, 0.45),
                (0.36, 0.24, 0.14, 1.0),
            )
            _append_pyramid(
                verts, norms, cols,
                Vec3(pos.x, pos.y + trunk_h * 0.85, pos.z),
                1.35 * scale_var, 2.2 * scale_var,
                (0.18, 0.48, 0.20, 1.0),
            )
            _append_pyramid(
                verts, norms, cols,
                Vec3(pos.x, pos.y + trunk_h * 1.45, pos.z),
                1.0 * scale_var, 1.8 * scale_var,
                (0.24, 0.56, 0.24, 1.0),
            )
        elif prop == "pine":
            trunk_h = 1.8 * scale_var
            _append_box(
                verts, norms, cols,
                Vec3(pos.x, pos.y + trunk_h * 0.5, pos.z),
                Vec3(0.4, trunk_h, 0.4),
                (0.30, 0.20, 0.12, 1.0),
            )
            _append_pyramid(
                verts, norms, cols,
                Vec3(pos.x, pos.y + trunk_h * 0.75, pos.z),
                1.2 * scale_var, 3.0 * scale_var,
                (0.13, 0.34, 0.24, 1.0),
            )
        elif prop == "rock":
            r_size = 0.9 * scale_var
            _append_box(
                verts, norms, cols,
                Vec3(pos.x, pos.y + r_size * 0.35, pos.z),
                Vec3(r_size * 1.3, r_size * 0.8, r_size * 1.1),
                (0.48, 0.49, 0.52, 1.0),
            )
        elif prop == "ruin":
            # Pilar reruntuhan di zona Wasteland (nuansa Rust / zona konflik)
            h = 3.2 * scale_var
            _append_box(
                verts, norms, cols,
                Vec3(pos.x, pos.y + h * 0.5, pos.z),
                Vec3(0.95, h, 0.95),
                (0.42, 0.40, 0.37, 1.0),
            )

    def unload(self) -> None:
        """Menghapus semua entitas chunk dari memori GPU/CPU."""
        for ent in self.entities:
            destroy(ent)
        self.entities.clear()
