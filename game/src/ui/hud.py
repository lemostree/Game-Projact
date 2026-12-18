"""HUD permainan: status survival, bioma, koordinat, seed, dan crosshair."""

from ursina import Color, Entity, Text, camera, color, destroy

from config import GameModePreset
from src.entities.player import SurvivalPlayer
from src.world.world_manager import WorldManager


class GameHUD:
    """Menampilkan informasi penting selama bermain."""

    def __init__(self, mode: GameModePreset, seed: int) -> None:
        self.root = Entity(parent=camera.ui)

        self.crosshair = Entity(
            parent=self.root,
            model="quad",
            color=Color(1, 1, 1, 0.8),
            scale=(0.008, 0.008),
        )

        mode_color = Color(0.45, 0.90, 0.55, 1) if mode.id == "chill" else Color(0.95, 0.42, 0.38, 1)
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
        self.stats_text = Text(
            parent=self.root,
            text="HP: 100  |  Lapar: 100  |  Haus: 100  |  Stamina: 100",
            position=(-0.85, -0.44),
            scale=0.95,
            color=color.white,
        )
        self.controls_text = Text(
            parent=self.root,
            text="[WASD] Jalan  [Shift] Lari  [Spasi] Lompat  [ESC] Pause/Cursor",
            position=(0.02, -0.44),
            scale=0.78,
            color=Color(0.9, 0.9, 0.9, 0.85),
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