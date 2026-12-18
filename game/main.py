"""Entry point utama TerraFront: 3D Low-Poly Open-World Survival (Ursina Engine)."""

import math
from typing import Optional

from ursina import AmbientLight, Color, DirectionalLight, Sky, Ursina, application, mouse, time, window

import config
from src.entities.player import SurvivalPlayer
from src.ui.hud import GameHUD
from src.ui.menu import MainMenu
from src.world.world_manager import WorldManager


class TerraFrontGame:
    """Mengelola state permainan, pencahayaan siang-malam, dunia, dan pemain."""

    def __init__(self) -> None:
        self.world: Optional[WorldManager] = None
        self.player: Optional[SurvivalPlayer] = None
        self.hud: Optional[GameHUD] = None

        # Mulai pada pagi menjelang siang (0.35 = ~08:24)
        self.day_fraction = 0.35

        # Pencahayaan & Langit
        self.sky = Sky()
        self.sun = DirectionalLight(shadows=False)
        self.sun.look_at((1, -1.2, 1))
        self.ambient = AmbientLight(color=Color(0.38, 0.42, 0.48, 1))

        # Tampilkan menu awal
        mouse.locked = False
        self.menu = MainMenu(on_start=self.start_world)

        def start_world(self, seed: int) -> None:
        mode = config.SURVIVAL_MODE
        self.world = WorldManager(seed=seed)
        self.player = SurvivalPlayer(world=self.world, mode=mode)
        self.world.preload_spawn(self.player.position, radius=2)
        self.hud = GameHUD(mode=mode, seed=seed)
        self.player.set_controls_active(True)

    def update(self) -> None:
        if self.world is None or self.player is None or self.hud is None:
            return

        # 1. Update siklus siang/malam
        self.day_fraction = (self.day_fraction + time.dt / config.DAY_LENGTH_SECONDS) % 1.0
        sun_angle = self.day_fraction * math.pi * 2.0
        sun_height = math.sin(sun_angle - math.pi * 0.5)  # -1 (tengah malam) .. +1 (siang)
        daylight = max(0.18, (sun_height + 1.0) * 0.5)

        self.sun.color = Color(daylight, daylight * 0.96, daylight * 0.88, 1)
        self.ambient.color = Color(0.15 + daylight * 0.30, 0.17 + daylight * 0.32, 0.22 + daylight * 0.34, 1)

        # 2. Update chunk open-world & HUD
        self.world.update(self.player.position, max_loads_per_frame=1)
        self.hud.update(self.player, self.world, self.day_fraction)

    def handle_input(self, key: str) -> None:
        if key == "escape" and self.player is not None:
            self.player.set_controls_active(not self.player.controls_active)
        elif key == "q" and self.player is not None and not self.player.controls_active:
            application.quit()


def main() -> None:
    app = Ursina(
        title=config.GAME_TITLE,
        borderless=config.WINDOW_BORDERLESS,
    )
    window.fps_counter.enabled = config.SHOW_FPS_COUNTER
    window.exit_button.visible = False

    game = TerraFrontGame()

    # Daftarkan callback global yang dibaca oleh Ursina
    import __main__
    __main__.update = game.update
    __main__.input = game.handle_input

    app.run()


if __name__ == "__main__":
    main()
