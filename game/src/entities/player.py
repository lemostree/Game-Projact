"""Kontroler pemain First-Person dan status survival (HP, Hunger, Thirst, Stamina)."""

from ursina import Entity, Vec3, camera, clamp, held_keys, mouse, time

import config
from config import GameModePreset
from src.world.world_manager import WorldManager


class SurvivalPlayer(Entity):
    """Pemain First-Person dengan gerak mulus, lompat, sprint, dan stat survival."""

    def __init__(self, world: WorldManager, mode: GameModePreset, **kwargs) -> None:
        super().__init__(**kwargs)
        self.world = world
        self.mode = mode

        self.camera_pivot = Entity(parent=self, y=config.PLAYER_EYE_HEIGHT)
        camera.parent = self.camera_pivot
        camera.position = (0, 0, 0)
        camera.rotation = (0, 0, 0)
        camera.fov = 85

        self.mouse_sensitivity = Vec3(45, 45, 0)
        self.velocity_y = 0.0
        self.grounded = False
        self.controls_active = True

        # Survival Stats (0 - 100)
        self.hp = 100.0
        self.hunger = 100.0
        self.thirst = 100.0
        self.stamina = 100.0

        self.spawn_safe()

    def spawn_safe(self) -> None:
        """Menempatkan pemain di daratan yang tidak tenggelam di air."""
        spawn_x, spawn_z = 0.0, 0.0
        for radius in range(0, 120, 4):
            for dx, dz in ((radius, 0), (-radius, 0), (0, radius), (0, -radius)):
                h = self.world.get_ground_height(dx, dz)
                if h > config.WATER_LEVEL + 1.0:
                    spawn_x, spawn_z = float(dx), float(dz)
                    self.position = Vec3(spawn_x, h + 1.5, spawn_z)
                    self.velocity_y = 0.0
                    return
        h = self.world.get_ground_height(spawn_x, spawn_z)
        self.position = Vec3(spawn_x, max(h, config.WATER_LEVEL) + 2.0, spawn_z)
        self.velocity_y = 0.0

    def set_controls_active(self, active: bool) -> None:
        self.controls_active = active
        mouse.locked = active

    def update(self) -> None:
        if not self.controls_active:
            return

        dt = min(time.dt, 0.05)

        # 1. Rotasi kamera dengan mouse
        self.rotation_y += mouse.velocity[0] * self.mouse_sensitivity.x
        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.mouse_sensitivity.y
        self.camera_pivot.rotation_x = clamp(self.camera_pivot.rotation_x, -85, 85)

        # 2. Arah gerak horizontal (WASD)
        move_dir = Vec3(
            self.forward * (held_keys["w"] - held_keys["s"])
            + self.right * (held_keys["d"] - held_keys["a"])
        )
        move_dir.y = 0
        is_moving = move_dir.length() > 0.001
        if is_moving:
            move_dir.normalize()

        # 3. Sprint & Stamina
        wants_sprint = bool(held_keys["shift"]) and is_moving and self.stamina > 5.0
        if wants_sprint:
            speed = config.PLAYER_SPRINT_SPEED
            self.stamina = max(0.0, self.stamina - 22.0 * dt)
        else:
            speed = config.PLAYER_WALK_SPEED
            self.stamina = min(100.0, self.stamina + 14.0 * dt)

        self.x += move_dir.x * speed * dt
        self.z += move_dir.z * speed * dt

        # 4. Gravitasi, lompat, dan kolisi permukaan tanah/air
        ground_y = self.world.get_ground_height(self.x, self.z)
        floor_y = max(ground_y, config.WATER_LEVEL - 0.4)

        if self.grounded and held_keys["space"]:
            self.velocity_y = config.PLAYER_JUMP_VELOCITY
            self.grounded = False

        self.velocity_y -= config.GRAVITY * dt
        self.y += self.velocity_y * dt

        if self.y <= floor_y:
            self.y = floor_y
            self.velocity_y = 0.0
            self.grounded = True
        else:
            self.grounded = False

        # 5. Update Survival Stats sesuai preset mode (Chill vs War)
        self.hunger = max(0.0, self.hunger - (self.mode.hunger_drain_per_min / 60.0) * dt)
        self.thirst = max(0.0, self.thirst - (self.mode.thirst_drain_per_min / 60.0) * dt)

        if self.hunger <= 0.0 or self.thirst <= 0.0:
            self.hp = max(0.0, self.hp - 1.5 * dt)
        elif self.mode.id == "chill" and self.hp < 100.0:
            self.hp = min(100.0, self.hp + 2.0 * dt)
