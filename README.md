# Yōtei Port — PS5 → PC port of Ghost of Yōtei

A port that runs **Ghost of Yōtei** (PS5, PPSA26344, v02.002.000) on Windows PC, built from the owner's own legally dumped copy.
It is a **hybrid**: the game's CPU code runs natively through an HLE runtime, and its GPU work goes through a PS5 GPU emulator with an ahead-of-time shader pipeline.

## ⚠️ This is a PORT, not an emulator

**The game's own x86-64 code runs natively on your PC CPU. Nothing is interpreted or emulated instruction by instruction.**
The PS5 and the PC share the same CPU architecture (x86-64), so the game binary is loaded and executed directly. Only the PS5 system libraries are replaced with PC versions, and the PS5 GPU shaders are recompiled to Vulkan (SPIR-V) and cached ahead of time.

> **No game files are in this repository, and none ever will be.** You need your own PS5 and your own dump. This repo only contains our patches and notes.

## 🙌 We need help

The game boots, plays its intro and reaches the menus with the 3D world behind them. Getting into the game itself is what is left, and more hands will get us there faster.

**The goal is a port that does not stutter, smoother than AstroHybrid.** The main rule is reverse engineering first: find out what the game really does, then fix it.

**Start here → [CONTRIBUTING.md](CONTRIBUTING.md)** (how to build it and send a change) and the [open issues](https://github.com/rwwo8/yotei-port/issues) (what to work on). Everyone whose work is merged is credited in [CONTRIBUTORS.md](CONTRIBUTORS.md).

## Status (2026-12-17)

| Area | State |
|---|---|
| Boot, Sony logo, intro video | ✅ works |
| Loading spinner gate (entitlements) | ✅ fixed |
| Bonus / gift screens, "Select an Experience" menu | ✅ reached, 3D world renders behind the menu (≈18–30 fps) |
| Graphics-mode screen | ✅ reached |
| World load after choosing a mode | 🟡 starts (ambience and audio stream in), then stalls while the NVIDIA driver compiles the world's shaders for the first time |
| Keyboard input | ✅ works (AnyPS5 key bindings through the bridge) |
| Controller (GameSir, XInput) | ❌ Windows reads it, but Kyty's SDL never connects it yet — under investigation |
| Shader pre-compile / pipeline cache / journal | ✅ on by default in our run script |
| Playable | ❌ not yet |

## Screenshots (Kyty window, RTX 4070 Ti)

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

