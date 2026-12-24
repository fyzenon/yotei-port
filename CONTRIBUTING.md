# Help us finish the Yōtei port

Everyone is welcome: C++ and Vulkan people, reverse engineers, testers, and people who write docs.
**Every merged contribution is credited** in [CONTRIBUTORS.md](CONTRIBUTORS.md), and your name stays on your commits.

## The goal: smoother than AstroHybrid

AstroHybrid showed that this kind of port can work, and our bridge comes from it. We want to go further: **a port that does not stutter.** That is the most important goal, and every change is judged by it.

- Shaders are compiled before play, not in the middle of it.
- Nothing slow goes into the frame loop. If a change can affect speed, measure before and after and post both numbers.
- A fix that works but stutters is not finished.

## The main rule: reverse engineering first

**Do not guess.** Before you change anything, find out what the game really does, and let that decide the fix.

- Read the game's own code in your dump (Ghidra, IDA or similar), watch it run, or capture a frame with RenderDoc.
- Write in your pull request what you found and where: the address, the function, the log line or the capture.
- Copying a fix from another project is fine only after you check that Yōtei has the same problem.
- A pull request with no evidence is sent back with questions, even if it seems to work.

## How can I help?

| You can... | Do this |
|---|---|
| Write C++ / Vulkan / shaders | Pick an [open issue](https://github.com/rwwo8/yotei-port/issues), say "I'm on it" there, fix it, open a pull request |
| Reverse engineer | Post what you find (addresses, structures, call order) in the issue it belongs to |
| Only test | Build it, run it, and open an issue with your GPU, CPU, the step where it stops, and the log |
| Write docs | Fix anything here that was unclear to you |

## Two rules that are never broken

1. **No game files.** No dumps, executables, keys, shaders, textures, sounds or decompiled game code, and no links to them. Do not ask for them either. You need your own PS5 and your own dump. Short facts are fine: an address, a structure layout, a few instructions that prove a point.
2. **No binaries.** We only take source code and text. Pull requests and issues with `.exe`, `.dll`, `.prx` or archives are closed. Do not run a binary a stranger sends you in this project's name.

## Build it (Windows 10/11, x64)

You need:

- [Git for Windows](https://git-scm.com/), [Python 3.10+](https://www.python.org/) and [CMake](https://cmake.org/)
- Visual Studio 2022 with **Desktop development with C++** (the free Build Tools are enough)
- [LLVM](https://github.com/llvm/llvm-project/releases) (we use 22.1.3): `clang-cl` and `lld-link`
- [WinLibs GCC 15.2.0, POSIX, UCRT](https://github.com/brechtsanders/winlibs_mingw/releases/tag/15.2.0posix-14.0.0-ucrt-r7): `gcc`, `g++`
- [Ninja](https://github.com/ninja-build/ninja/releases) and [glslang](https://github.com/KhronosGroup/glslang/releases)
- An NVIDIA or AMD GPU with current Vulkan drivers. We have only tested an RTX 4070 Ti with an Intel i7-13700KF.

Put the tools on `PATH`, or unpack them into `toolchain\llvm`, `toolchain\mingw64`, `toolchain\ninja` and `toolchain\glslang` in this folder. Use a short path without spaces, such as `C:\yotei-port`.

```powershell
git clone https://github.com/rwwo8/yotei-port
cd yotei-port
python scripts/yotei.py setup
python scripts/yotei.py build
python scripts/yotei.py game "D:\path\to\your\own\dump"
run\run.cmd
```

- `setup` downloads AnyPS5 and Kyty at the exact commits we use and applies everything in `patches/`.
- `build` compiles both. After a change, `build kyty` or `build anyps5` compiles only that one; run `game` again to copy the result into `run\`.
- `game` needs a **decrypted** dump of PPSA26344, version 02.002.000: the folder that holds `eboot.bin`. It only reads the dump.

**The loading spinner never ends?** The game is waiting for an add-on entitlement. AnyPS5 reads the ones you own from `run\anyps5-entitlements.ini`, one label per line.

**Controls:** keyboard, mouse and controllers work. Arrow keys move, Enter or Space is ✕, and vibration follows the game's setting.

## Send your change

The real code is in `upstream\kyty` (GPU, shaders, window) and `upstream\anyps5` (CPU, system libraries). This repository stores our changes to them as numbered patch files, so you add a patch file:

1. Fork this repository on GitHub and work in a clone of your fork.
2. Make your change in `upstream\kyty` or `upstream\anyps5` and commit it there. One fix per commit. Say **what** was wrong and **how you know** (log line, address, capture).
3. Turn the commit into the next numbered patch. For Kyty, if the last patch is `0012`:

   ```powershell
   git -C upstream/kyty format-patch -1 --start-number 13 -o ../../patches/kyty
   ```

   For AnyPS5 use `upstream/anyps5` and `../../patches/anyps5`.
4. Add your name to [CONTRIBUTORS.md](CONTRIBUTORS.md), commit both files, push, and open a pull request.

If someone else's patch took your number first, do not worry: we renumber it when we merge.

**What happens next:** we read the patch, build it ourselves from source and run it, then merge it or tell you what to change. Nothing is merged unread.

## What makes a change easy to accept

- **It is a port, not an emulator.** Prefer running the game's own code and fixing the real cause. Please do not skip a feature just to hide a crash.
- AI tools are fine. You are responsible for what you send: understand it and test it.
- Your change is licensed GPL-2.0, like the rest of the project. If you take code from another project, name it and check that its license allows it.
