"""Menu awal untuk memilih mode (Chill vs War) dan Seed dunia acak."""

import random
from typing import Callable

from ursina import Button, Entity, InputField, Text, camera, color, destroy

import config


class MainMenu:
    """Overlay menu awal sebelum masuk ke dunia 3D."""

    def __init__(self, on_start: Callable[[str, int], None]) -> None:
        self.on_start = on_start
        self.selected_mode = "chill"

        self.root = Entity(parent=camera.ui)
        self.backdrop = Entity(
            parent=self.root,
            model="quad",
            scale=(2, 2),
            color=color.rgba(14, 20, 28, 220),
            z=1,
        )

        Text(
            parent=self.root,
            text=config.GAME_TITLE,
            origin=(0, 0),
            y=0.32,
            scale=2.2,
            color=color.white,
        )
        Text(
            parent=self.root,
            text="Pilih gaya bermainmu: santai membangun (Minecraft) atau bertahan & perang (Rust)",
            origin=(0, 0),
            y=0.23,
            scale=1.0,
            color=color.rgb(200, 215, 230),
        )

        # Tombol pilihan mode
        self.btn_chill = Button(
            parent=self.root,
            text="CHILL MODE\n(Explore & Build)",
            position=(-0.22, 0.06),
            scale=(0.36, 0.14),
            color=color.rgb(46, 138, 87),
            on_click=lambda: self._select_mode("chill"),
        )
        self.btn_war = Button(
            parent=self.root,
            text="WAR MODE\n(Survive & Raid)",
            position=(0.22, 0.06),
            scale=(0.36, 0.14),
            color=color.rgb(95, 48, 48),
            on_click=lambda: self._select_mode("war"),
        )

        self.mode_desc = Text(
            parent=self.root,
            text=config.GAME_MODES["chill"].description,
            origin=(0, 0),
            y=-0.06,
            scale=0.9,
            color=color.rgb(220, 235, 220),
        )

        # Input Seed opsional
        Text(
            parent=self.root,
            text="World Seed (kosongkan untuk acak):",
            origin=(0, 0),
            y=-0.16,
            scale=0.9,
            color=color.white,
        )
        self.seed_input = InputField(
            parent=self.root,
            default_value="",
            position=(0, -0.22),
            scale=(0.36, 0.06),
            limit_content_to="0123456789-",
        )

        self.btn_start = Button(
            parent=self.root,
            text="MULAI DUNIA BARU",
            position=(0, -0.34),
            scale=(0.34, 0.085),
            color=color.rgb(45, 115, 195),
            on_click=self._handle_start,
        )

        self._select_mode("chill")

    def _select_mode(self, mode_id: str) -> None:
        self.selected_mode = mode_id
        if mode_id == "chill":
            self.btn_chill.color = color.rgb(46, 155, 92)
            self.btn_war.color = color.rgb(75, 42, 42)
            self.mode_desc.color = color.rgb(180, 240, 195)
        else:
            self.btn_chill.color = color.rgb(38, 75, 55)
            self.btn_war.color = color.rgb(185, 62, 55)
            self.mode_desc.color = color.rgb(245, 190, 185)
        self.mode_desc.text = config.GAME_MODES[mode_id].description

    def _handle_start(self) -> None:
        raw_seed = self.seed_input.text.strip()
        if raw_seed and raw_seed != "-":
            try:
                seed = int(raw_seed)
            except ValueError:
                seed = random.randint(10000, 999999)
        else:
            seed = random.randint(10000, 999999)

        destroy(self.root)
        self.on_start(self.selected_mode, seed)
