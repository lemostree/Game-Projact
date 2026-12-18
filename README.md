# TerraFront: Chill & War Survival (Prototipe Fase 1)

Game **3D Low-Poly Open-World Survival** berbasis **Python + Ursina Engine** dengan *procedural world generation* acak, memadukan gaya bermain santai ala Minecraft (**Chill Mode**) dan bertahan hidup/perang ala Rust (**War Mode**).

## Cara Menjalankan

```powershell
# Aktifkan virtual environment
.\.venv\Scripts\Activate.ps1

# Jalankan game
python main.py
```

Atau langsung tanpa aktivasi:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Kontrol Dasar
- **WASD**: Berjalan
- **Shift**: Lari (*Sprint* — memakai stamina)
- **Spasi**: Lompat
- **Mouse**: Melihat sekeliling
- **ESC**: Pause / Tampilkan kursor mouse (tekan **Q** saat pause untuk keluar)

## Fitur Fase 1
- Menu awal untuk memilih **Chill Mode** atau **War Mode** serta memasukkan **Seed** (atau acak otomatis).
- Dunia 3D *low-poly* tak terbatas berbasis *chunk* (load/unload otomatis di sekitar pemain).
- 6 zona bioma prosedural (*Water, Sand, Plains, Forest, Wasteland/Ruins, Mountain, Snow*) lengkap dengan pohon, cemara, batu, dan pilar reruntuhan.
- Siklus Siang/Malam dinamis dan HUD status survival (HP, Lapar, Haus, Stamina).
