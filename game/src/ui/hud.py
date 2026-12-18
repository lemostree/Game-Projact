"""HUD permainan: status survival, bioma, koordinat, seed, dan crosshair."""

from ursina import Entity, Text, camera, color, destroy

from config import GameModePreset
from src.entities.player import SurvivalPlayer
from src.world.world_manager import WorldManager


class GameHUD:
    """Menampilkan informasi penting selama bermain."""

    def __init__(self, mode: GameModePreset, seed: int) -> None:
        self.root = Entity(parent=camera.ui)

        # Crosshair sederhana di tengah layar
        self.crosshair = Entity(
            parent=self.root,
            model="quad",
            color=color.rgba(255, 255, 255, 190),
            scale=(0.008, 0.008),
        )

        # Info Mode & Dunia (kiri atas)
        mode_color = color.rgb(110, 220, 140) if mode.id == "chill" else color.rgb(240, 105, 95)
        self.mode_text = Text(
            parent=self.root,
            text=f"{mode.label}  |  Seed: {seed}",
            position=(-0.85, 0.47),
            scale=1.0,
            color=mode_color,
        )
        self.location_text = Text(
            parent=self.root,
            text="Bioma: -  |  Pos: (0, 0, 0)  |  Waktu: 12:00",
            position=(-0.85, 0.43),
            scale=0.85,
            color=color.white,
        )

        # Bar Status Survival (kiri bawah)
        self.stats_text = Text(
            parent=self.root,
            text="HP: 100  |  Lapar: 100  |  Haus: 100  |  Stamina: 100",
            position=(-0.85, -0.44),
            scale=0.95,
            color=color.rgb(245, 245, 245),
        )

        # Petunjuk kontrol (kanan bawah)
        self.controls_text = Text(
            parent=self.root,
            text="[WASD] Jalan  [Shift] Lari  [Spasi] Lompat  [ESC] Pause/Cursor",
            position=(0.02, -0.44),
            scale=0.78,
            color=color.rgba(230, 230, 230, 200),
        )

    def update(self, player: SurvivalPlayer, world: WorldManager, day_fraction: float) -> None:
        biome = world.get_biome_at(player.x, player.z).upper()
        total_minutes = int(day_fraction * 24 * 60) % (24 * 60)
        hours = total_minutes // 60
        minutes = total_minutes % 60

        self.location_text.text = (
            f"Bioma: {biome}  |  Pos: ({int(player.x)}, {int(player.y)}, {int(player.z)})  "
            f"|  Chunk Aktif: {len(world.chunks)}  |  Jam: {hours:02d}:{minutes:02d}"
        )
        self.stats_text.text = (
            f"HP: {int(player.hp)}   |   Lapar: {int(player.hunger)}   "
            f"|   Haus: {int(player.thirst)}   |   Stamina: {int(player.stamina)}"
        )

    def destroy(self) -> None:
        destroy(self.root)
