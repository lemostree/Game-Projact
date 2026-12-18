"""Menu awal sederhana: 1 mode survival dengan random seed otomatis."""

import random
from typing import Callable

from ursina import Button, Color, Entity, Text, camera, color, destroy

import config


class MainMenu:
    """Overlay menu awal sebelum masuk ke dunia 3D."""

    def __init__(self, on_start: Callable[[int], None]) -> None:
        self.on_start = on_start

        self.root = Entity(parent=camera.ui)
        self.backdrop = Entity(
            parent=self.root,
            model="quad",
            scale=(2, 2),
            color=Color(0.06, 0.08, 0.12, 0.92),
            z=1,
        )

        Text(
            parent=self.root,
            text=config.GAME_TITLE,
            origin=(0, 0),
            y=0.22,
            scale=2.3,
            color=color.white,
        )
        Text(
            parent=self.root,
            text=config.SURVIVAL_MODE.description,
            origin=(0, 0),
            y=0.11,
            scale=1.0,
            color=Color(0.80, 0.86, 0.92, 1),
        )

        self.btn_start = Button(
            parent=self.root,
            text="MULAI DUNIA BARU",
            position=(0, -0.06),
            scale=(0.36, 0.10),
            color=Color(0.18, 0.56, 0.36, 1),
            on_click=self._handle_start,
        )

        Text(
            parent=self.root,
            text="Dunia & Seed akan dibuat secara acak otomatis",
            origin=(0, 0),
            y=-0.18,
            scale=0.85,
            color=Color(0.65, 0.72, 0.80, 1),
        )

    def _handle_start(self) -> None:
        seed = random.randint(100000, 9999999)
        destroy(self.root)
        self.on_start(seed)