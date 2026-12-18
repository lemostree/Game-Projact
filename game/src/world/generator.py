"""Generator dunia prosedural (tinggi tanah, bioma, warna low-poly, dan prop)."""

import hashlib
import math
from typing import Optional, Tuple

from opensimplex import OpenSimplex

import config


BIOME_COLORS = {
    "water": (0.14, 0.45, 0.72, 1.0),
    "sand": (0.85, 0.78, 0.56, 1.0),
    "plains": (0.43, 0.68, 0.30, 1.0),
    "forest": (0.24, 0.52, 0.25, 1.0),
    "wasteland": (0.58, 0.46, 0.34, 1.0),
    "mountain": (0.47, 0.48, 0.50, 1.0),
    "snow": (0.90, 0.93, 0.96, 1.0),
}


class WorldGenerator:
    """Menghasilkan ketinggian, bioma, dan penempatan objek secara deterministik dari seed."""

    def __init__(self, seed: int) -> None:
        self.seed = int(seed)
        self._elev_noise = OpenSimplex(seed=self.seed)
        self._moist_noise = OpenSimplex(seed=self.seed + 101)
        self._temp_noise = OpenSimplex(seed=self.seed + 202)

    def _fbm(self, noise_obj: OpenSimplex, x: float, z: float, scale: float, octaves: int = 3) -> float:
        value = 0.0
        amplitude = 1.0
        frequency = scale
        max_amp = 0.0
        for _ in range(octaves):
            value += noise_obj.noise2(x * frequency, z * frequency) * amplitude
            max_amp += amplitude
            amplitude *= 0.5
            frequency *= 2.0
        return value / max_amp  # rentang kira-kira [-1, 1]

    def get_height(self, wx: float, wz: float) -> float:
        """Ketinggian tanah pada koordinat dunia (wx, wz)."""
        raw = self._fbm(self._elev_noise, wx, wz, config.ELEVATION_SCALE, octaves=4)
        normalized = (raw + 1.0) * 0.5  # [0, 1]
        # Kurva pangkat agar lembah lebih landai dan gunung lebih menonjol
        shaped = math.pow(max(0.0, normalized), 1.45)
        return shaped * config.TERRAIN_MAX_HEIGHT - 2.2

    def get_biome(self, wx: float, wz: float, height: Optional[float] = None) -> str:
        """Menentukan bioma berdasarkan ketinggian, kelembapan, dan suhu."""
        if height is None:
            height = self.get_height(wx, wz)

        if height <= config.WATER_LEVEL:
            return "water"
        if height <= config.WATER_LEVEL + 0.85:
            return "sand"
        if height >= config.TERRAIN_MAX_HEIGHT * 0.62:
            return "snow"
        if height >= config.TERRAIN_MAX_HEIGHT * 0.45:
            return "mountain"

        moisture = (self._fbm(self._moist_noise, wx, wz, config.MOISTURE_SCALE, octaves=2) + 1.0) * 0.5
        temp = (self._fbm(self._temp_noise, wx, wz, config.TEMP_SCALE, octaves=2) + 1.0) * 0.5

        if moisture < 0.40 and temp > 0.48:
            return "wasteland"
        if moisture > 0.53:
            return "forest"
        return "plains"

    def get_tile_hash(self, gx: int, gz: int) -> float:
        """Hash deterministik [0, 1) untuk koordinat grid (gx, gz)."""
        key = f"{self.seed}:{gx}:{gz}".encode("utf-8")
        digest = hashlib.blake2b(key, digest_size=4).digest()
        return int.from_bytes(digest, "little") / 0xFFFFFFFF

    def get_face_color(self, biome: str, gx: int, gz: int) -> Tuple[float, float, float, float]:
        """Warna RGBA low-poly dengan sedikit variasi acak agar tekstur faceted terlihat hidup."""
        base = BIOME_COLORS.get(biome, BIOME_COLORS["plains"])
        jitter = (self.get_tile_hash(gx * 3 + 7, gz * 5 + 11) - 0.5) * 0.08
        r = min(1.0, max(0.0, base[0] + jitter))
        g = min(1.0, max(0.0, base[1] + jitter))
        b = min(1.0, max(0.0, base[2] + jitter))
        return (r, g, b, base[3])

    def get_prop_type(self, gx: int, gz: int, biome: str) -> Optional[str]:
        """Menentukan apakah sebuah sel memiliki pohon, batu, atau reruntuhan."""
        if biome in ("water", "sand"):
            return None

        roll = self.get_tile_hash(gx, gz)
        if biome == "forest":
            if roll < 0.14:
                return "tree"
            if roll < 0.16:
                return "rock"
        elif biome == "plains":
            if roll < 0.03:
                return "tree"
            if roll < 0.045:
                return "rock"
        elif biome == "mountain":
            if roll < 0.09:
                return "rock"
            if roll < 0.11:
                return "pine"
        elif biome == "snow":
            if roll < 0.05:
                return "pine"
            if roll < 0.075:
                return "rock"
        elif biome == "wasteland":
            if roll < 0.045:
                return "rock"
            if roll < 0.065:
                return "ruin"
        return None
