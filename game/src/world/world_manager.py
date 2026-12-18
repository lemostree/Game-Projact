"""Manajer open-world: memuat dan menghapus chunk secara dinamis di sekitar pemain."""

import math
from typing import Dict, Tuple

from ursina import Vec3

import config
from src.world.chunk import TerrainChunk
from src.world.generator import WorldGenerator


class WorldManager:
    """Mengelola chunk aktif agar dunia terasa tak terbatas dengan FPS tetap stabil."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.generator = WorldGenerator(seed=seed)
        self.chunks: Dict[Tuple[int, int], TerrainChunk] = {}
        self.chunk_world_size = config.CHUNK_SIZE * config.TILE_SCALE

    def world_to_chunk(self, wx: float, wz: float) -> Tuple[int, int]:
        cx = math.floor(wx / self.chunk_world_size)
        cz = math.floor(wz / self.chunk_world_size)
        return (cx, cz)

    def get_ground_height(self, wx: float, wz: float) -> float:
        """Interpolasi ketinggian tanah agar langkah pemain mulus mengikuti mesh."""
        scale = config.TILE_SCALE
        gx = math.floor(wx / scale)
        gz = math.floor(wz / scale)
        fx = (wx / scale) - gx
        fz = (wz / scale) - gz

        h00 = self.generator.get_height(gx * scale, gz * scale)
        h10 = self.generator.get_height((gx + 1) * scale, gz * scale)
        h01 = self.generator.get_height(gx * scale, (gz + 1) * scale)
        h11 = self.generator.get_height((gx + 1) * scale, (gz + 1) * scale)

        h0 = h00 * (1.0 - fx) + h10 * fx
        h1 = h01 * (1.0 - fx) + h11 * fx
        return h0 * (1.0 - fz) + h1 * fz

    def get_biome_at(self, wx: float, wz: float) -> str:
        h = self.get_ground_height(wx, wz)
        return self.generator.get_biome(wx, wz, h)

    def preload_spawn(self, center_pos: Vec3, radius: int = 2) -> None:
        """Muat beberapa chunk di sekitar titik spawn sebelum permainan dimulai."""
        pcx, pcz = self.world_to_chunk(center_pos.x, center_pos.z)
        for dx in range(-radius, radius + 1):
            for dz in range(-radius, radius + 1):
                coord = (pcx + dx, pcz + dz)
                if coord not in self.chunks:
                    self.chunks[coord] = TerrainChunk(coord[0], coord[1], self.generator)

    def update(self, player_pos: Vec3, max_loads_per_frame: int = 1) -> None:
        """Memuat chunk baru terdekat dan membongkar chunk yang terlalu jauh."""
        pcx, pcz = self.world_to_chunk(player_pos.x, player_pos.z)
        rd = config.RENDER_DISTANCE

        # 1. Unload chunk yang jauh
        to_remove = [
            coord
            for coord in self.chunks
            if abs(coord[0] - pcx) > rd + 1 or abs(coord[1] - pcz) > rd + 1
        ]
        for coord in to_remove:
            self.chunks[coord].unload()
            del self.chunks[coord]

        # 2. Cari chunk yang belum dimuat dalam radius render, urutkan dari terdekat
        missing = []
        for dx in range(-rd, rd + 1):
            for dz in range(-rd, rd + 1):
                coord = (pcx + dx, pcz + dz)
                if coord not in self.chunks:
                    missing.append((dx * dx + dz * dz, coord))

        if not missing:
            return

        missing.sort(key=lambda item: item[0])
        for _, coord in missing[:max_loads_per_frame]:
            self.chunks[coord] = TerrainChunk(coord[0], coord[1], self.generator)

    def clear(self) -> None:
        for chunk in self.chunks.values():
            chunk.unload()
        self.chunks.clear()
