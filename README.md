# Runaway of Danya

This repository contains a small Pygame platformer.  The game can be run
directly from the sources or packaged into a standalone executable.

## Installation

Install the runtime dependencies:

```bash
pip install pygame
```

To build an executable you will also need PyInstaller:

```bash
pip install pyinstaller
```

## Running the game

```bash
python main.py
```

## Building an executable

Use the helper script that wraps PyInstaller:

```bash
python build_exe.py
```

After the build completes, the executable can be found in the `dist/`
directory.