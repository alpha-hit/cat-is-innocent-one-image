# The Domino Alibi

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/alpha-hit/cat-is-innocent-one-image/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/alpha-hit/cat-is-innocent-one-image/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

One single-frame picture for make.fun's **"One Image: The Cat Is
Innocent"** bounty: a cat acting perfectly innocent, with the
evidence of its harmless mischief right beside it.

## The picture

A very large orange tabby sits upright on a rug beneath a golden
arch, like a saint in a portrait niche — eyes serenely closed, tail
wrapped neatly around its front, the picture of blameless
meditation. One paw, however, rests flat and casual on top of the
last domino in a long chain that lies toppled across the floor:
flat at the paw, leaning harder and harder mid-chain, one domino
still caught mid-fall, and the far end still standing, untouched.

The innocent pose and the incriminating clue collide in a single
glance — no caption, no text in the image, one visual clue carrying
the whole joke. Bold flat shapes and high contrast keep it readable
at thumbnail size.

Everything is drawn in code with Pillow: the room, the window, the
arch, the cat, and each domino (rotated into its stage of falling,
pips and all). No network, no external assets, fixed geometry, so
the output is byte-for-byte deterministic. The scene is rendered at
2x and downscaled for clean anti-aliased edges.

![The Domino Alibi](cat-innocent.png)

## Run it

Requires Python 3 and Pillow (`pip install Pillow`).

```bash
python3 main.py                # writes cat-innocent.png (1200x900)
python3 main.py --out art.png  # or choose the output path
```

## License

MIT — see [LICENSE](LICENSE).
