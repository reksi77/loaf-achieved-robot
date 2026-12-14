# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reksi77/loaf-achieved-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reksi77/loaf-achieved-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny earnest kitchen robot stands on tiptoe on a wooden counter and hoists
its first sourdough overhead like a trophy. The loaf is nearly as big as the
robot and sags over the edge of its board, leaning like it might slide off.
One glowing amber eye squints shut with pride; the other stays wide, watching
the slide. Flour dusts its face and apron — handprint included — and puffs in
a small cloud around the board, in a warm, cosy kitchen lit by morning window
light.

The image is drawn entirely procedurally with Python and Pillow: layered
gradients, soft shadows, blurred background shapes, and a 2048x2048
supersample downscaled to exactly 1024x1024 for smooth, film-like edges.
Rendering is deterministic — every run produces a byte-identical PNG.

## Run

```sh
pip install Pillow
python3 main.py            # writes /output/entry.png
python3 main.py preview.png  # or pass any output path for a local preview
```

The `ENTRY_OUTPUT` environment variable can also set the output path.
Output is a 1024x1024 PNG, well under 1 MiB.
