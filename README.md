# Wall-E

A flow-field wallpaper generator written in Python.

![WALL-E Preview](assets/example.png)

## Installation

```bash
pip install walle-cli
```

## Usage

Generate a random composition:

```bash
walle
```

Generate a reproducible composition:

```bash
walle --seed 29
```

Customize the output resolution:

```bash
walle --seed 29 --width 3840 --height 2160
```

## Features

- Procedural flow-field generation
- Perlin noise-based patterns
- Randomized compositions
- Reproducible generations using seeds
- High-resolution PNG export

## Requirements

- Python 3.10+
- Pillow
- NumPy
- noise

## License

MIT License.
