"""Konfigurasi utama untuk game 3D Open-World Survival (Chill / War)."""

from dataclasses import dataclass

# Pengaturan Layar & Umum
GAME_TITLE = "TerraFront: Chill & War Survival"
WINDOW_BORDERLESS = False
SHOW_FPS_COUNTER = True

# Pengaturan Dunia Prosedural
CHUNK_SIZE = 16          # Jumlah sel per sisi chunk (16x16)
TILE_SCALE = 2.0         # Ukuran 1 sel dalam unit dunia (32x32 unit per chunk)
RENDER_DISTANCE = 3      # Radius chunk di sekitar pemain (3 => 7x7 chunk aktif)
TERRAIN_MAX_HEIGHT = 18.0
WATER_LEVEL = 1.2

# Skala Noise (lebih kecil = bukit lebih lebar dan halus)
ELEVATION_SCALE = 0.018
MOISTURE_SCALE = 0.010
TEMP_SCALE = 0.008

# Pengaturan Pemain
PLAYER_WALK_SPEED = 7.0
PLAYER_SPRINT_SPEED = 12.0
PLAYER_JUMP_VELOCITY = 8.5
GRAVITY = 22.0
PLAYER_EYE_HEIGHT = 1.8

# Siklus Siang/Malam (dalam detik dunia nyata untuk 1 hari penuh)
DAY_LENGTH_SECONDS = 240.0


@dataclass(frozen=True)
class GameModePreset:
    """Preset aturan untuk gaya bermain Chill vs War."""

    id: str
    label: str
    description: str
    hunger_drain_per_min: float
    thirst_drain_per_min: float
    raiders_enabled: bool
    resource_multiplier: float


GAME_MODES = {
    "chill": GameModePreset(
        id="chill",
        label="CHILL MODE (Explore & Build)",
        description="Santai ala Minecraft: tanpa raid, lapar/haus sangat lambat, fokus eksplorasi & bangun markas.",
        hunger_drain_per_min=1.5,
        thirst_drain_per_min=2.0,
        raiders_enabled=False,
        resource_multiplier=1.5,
    ),
    "war": GameModePreset(
        id="war",
        label="WAR MODE (Survive & Raid)",
        description="Bertahan hidup ala Rust: sumber daya lebih ketat, zona konflik & persiapan raid AI.",
        hunger_drain_per_min=6.0,
        thirst_drain_per_min=8.0,
        raiders_enabled=True,
        resource_multiplier=1.0,
    ),
}
