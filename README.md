# Yōtei Port — PS5 → PC port of Ghost of Yōtei

A port that runs **Ghost of Yōtei** (PS5, PPSA26344, v02.002.000) on Windows PC, built from the owner's own legally dumped copy.
It is a **hybrid**: the game's CPU code runs natively through an HLE runtime, and its GPU work goes through a PS5 GPU emulator with an ahead-of-time shader pipeline.

## ⚠️ This is a PORT, not an emulator

**The game's own x86-64 code runs natively on your PC CPU. Nothing is interpreted or emulated instruction by instruction.**
The PS5 and the PC share the same CPU architecture (x86-64), so the game binary is loaded and executed directly. Only the PS5 system libraries are replaced with PC versions, and the PS5 GPU shaders are recompiled to Vulkan (SPIR-V) and cached ahead of time.

> **No game files are in this repository, and none ever will be.** You need your own PS5 and your own dump. This repo only contains our patches and notes.

## 📢 Update status

Big steps only, newest first.

### 2026-12-23: first gameplay clip

![Riding through the golden field, 10 seconds](videos/golden-field-ride.webp)

This is real gameplay from our PC port. [Download the 1080p video](https://github.com/rwwo8/yotei-port/raw/main/videos/golden-field-ride.mp4) (10 seconds, no sound, 9 MB).

- **The open world is playable:** boot, menus, saves, the map and riding around all work.
- **The picture is much cleaner and sharper** than in our earlier builds.
- **Controllers work,** and so do mouse and keyboard.
- **Speed today:** about 15 to 30 fps in the open world, and around 20 fps in this clip. The flower fields are the heaviest part so far. PC: RTX 4070 Ti, i7-13700KF, 32 GB RAM.
- **Still being fixed:** short freezes, high memory use, and a crash that sometimes happens when loading into the world.
- **Next:** a proper test build.

### 2026-12-23, earlier: you can play in the open world

![The open world](screenshots/04-open-world.jpg)

| Golden field | Faces |
|---|---|
| ![A field at the start area](screenshots/05-golden-field.jpg) | ![The hero's face](screenshots/06-face.jpg) |

- **The open world is playable.** Boot, menus, saves, the map and the world all work.
- **The picture is smooth and clear.** Faces, grass, clothes and lighting are drawn as they should be.
- **Motion is much smoother.** The time between two shown frames now changes by about 3 ms from frame to frame. It was about 14 ms.
- **Controllers and vibration work.** Vibration follows the game's own setting.
- **Speed today:** about 23 to 27 fps in the open world on an RTX 4070 Ti and i7-13700KF, with a shorter draw distance than on PS5. Heavy story scenes are slower.
- **Still open:** short freezes when a new area loads, high memory use (about 24 GB), flowers that appear late, some flicker on far buildings, and a white area in the sky after closing the map.
- **Next:** stability and frame rate, then a test build for everyone. The new code comes with that build and is not in this repository yet.

## 🙌 We need help

The game boots, loads a save and is playable in the open world. Stability and speed are what is left, and more hands will get us there faster.

**The goal is a port that does not stutter, smoother than AstroHybrid.** The main rule is reverse engineering first: find out what the game really does, then fix it.

**Start here → [CONTRIBUTING.md](CONTRIBUTING.md)** (how to build it and send a change) and the [open issues](https://github.com/rwwo8/yotei-port/issues) (what to work on). Everyone whose work is merged is credited in [CONTRIBUTORS.md](CONTRIBUTORS.md).

## Status (2026-12-23)

| Area | State |
|---|---|
| Boot, intro video, menus | ✅ works |
| Loading a save, open world | ✅ playable, about 15 to 30 fps; loading into the world sometimes crashes |
| Faces, textures, lighting | ✅ look right in the scenes we checked |
| Saves | ✅ works |
| Keyboard and mouse | ✅ works |
| Controllers, vibration | ✅ works |
| Shader preparation and cache | ✅ on by default |
| Draw distance | 🟡 shorter than on PS5, to keep the frame rate up |
| Far buildings, sky after closing the map | 🟡 can flicker or turn white |
| Memory use | 🟡 about 24 GB, 32 GB of RAM recommended |
| Heavy story scenes | 🟡 slow |
| Test build for everyone | ❌ not yet |

## Older screenshots (2026-12-17)

| Gift screen | Select an Experience (3D world behind the menu) | Graphics mode |
|---|---|---|
| ![Gift screen](screenshots/01-gift-screen.png) | ![Select an Experience](screenshots/02-select-experience.png) | ![Graphics mode](screenshots/03-graphics-mode.png) |

Screenshots show the game running in our port; the game's art belongs to its owners.

## What we changed (see `patches/`)

The patches apply in order on public commits: AnyPS5 `319621ba2e` and KytyPS5 `744705ee`. `scripts/yotei.py setup` does it for you. The first 4 AnyPS5 patches and the first 7 Kyty patches are the bridge from AstroHybrid, by its author. Ours follow:

- **Kyty: missing AGC functions** the game imports, and direct-memory calls that now go to Kyty's memory.
- **Kyty: shader structure** — `KYTY_CFG_CLONE_TAILS` copies small shared blocks. Without it one compute shader took about 6 seconds per dispatch.
- **Kyty: FLAT/GLOBAL memory** — 16-bit (D16) loads, and compute shaders that write through a raw address. Those used to abort; now they write through BDA and record the written pages (compute only; other stages still refuse).
- **Kyty: flip-pending fix** — the render thread no longer spins on `sceVideoOutIsFlipPending`.
- **Kyty + AnyPS5: input bridge** — the window's keyboard and mouse reach the game through AnyPS5's own bindings (ABI 1.5).
- **AnyPS5: memory calls and trace lines** — `CheckedReleaseDirectMemory` and `BatchMap2` go to Kyty; trace lines for the video decoder (patch 0005).
- **Kyty: F6 and the mouse touchpad** — while the host owns the window input, F6 switches the mouse to the touchpad and the contacts reach the game through the pad relay (patch 0013).
- **Kyty: test-build logging** — stderr log of the mouse touchpad contact points and mode changes (patch 0014), and a touchpad sample log of the input relay (patch 0015).
- **Kyty: upload inside the memory tracker callback** — `UploadCopies` no longer waits for the staging ring while the tracker's upload callback runs; a full ring uses the temporary buffer below it (patch 0016).
- **Kyty: internal render resolution** — `KYTY_GAME_RENDER_RES=native|100|<percent>|<W>x<H>` sets every entry of the game's own dynamic-resolution table (plain pixels) so the 3D scene renders at that size steadily; a percent is that share of 3840x2160 rounded to the nearest even number. The output and the UI stay at 3840x2160 (patch 0017).

## How it works

1. **CPU / OS** — AnyPS5 loads the game's ELF and runs it natively, replacing PS5 system libraries with PC implementations (HLE).
2. **GPU** — Kyty (KytyPS5) recompiles PS5 shaders to SPIR-V and runs the command buffers on Vulkan.
3. **Bridge** — the AstroHybrid approach links the two: `APS5_GPU_ENGINE=kyty`, with Kyty loaded as `kyty_gpu.dll`.
4. **Reverse engineering first** — every fix starts from the game's own code (disassembly, xrefs, live memory reads, RenderDoc), not guesses.

## Credits

This project stands on the work of others. Thank you:

- **[AnyPS5](https://github.com/boykopovar/AnyPS5)** by boykopovar — the CPU/OS HLE runtime (GPL-2.0).
- **[KytyPS5](https://github.com/Jetsku/KytyPS5)** by Jetsku, based on **[Kyty](https://github.com/InoriRus/Kyty)** by InoriRus — the PS5 GPU emulation and shader recompiler (GPL-2.0).
- **[AstroHybrid / pcportastrobot](https://github.com/imnotsharingmyname/pcportastrobot)** — the hybrid AnyPS5 + Kyty design this port is modelled on.
- **[SharpEmu](https://github.com/sharpemu/sharpemu)** — reference for PS5 behaviour (GPL-2.0-or-later).
- **[console-skill](https://github.com/Jakeschincariol/console-skill)** by Jakeschincariol — console architecture notes.
- Tools: LLVM/Clang, Ninja, Vulkan SDK, RenderDoc, Capstone, SDL.
- Built with Claude (Anthropic) and Codex (OpenAI).

Ghost of Yōtei is © Sony Interactive Entertainment / Sucker Punch Productions. This project is not affiliated with or endorsed by them. No game code, assets or art are included.

## License

GPL-2.0, the same as AnyPS5 and Kyty (see `LICENSE`).
