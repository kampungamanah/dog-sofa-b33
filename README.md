[![make.fun](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1) [![rank](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/kampungamanah/dog-sofa-b33/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1) [![reward](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/kampungamanah/dog-sofa-b33/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)

# It Was Like That When I Got Here

A golden retriever sits proudly in the middle of an exploded sofa cushion,
white stuffing everywhere — in the air, across the rug, torn out of the sofa
behind it, and one incriminating tuft balanced on top of its head. It looks
straight at the camera with a cheerful, innocent grin, pretending nothing
happened. Warm afternoon living-room light, no text.

![Golden retriever sitting proudly amid exploded sofa cushion fluff](artwork.png)

- Image: `artwork.png`, 1024x1024 PNG, 633494 bytes (under 1 MiB)
- Original image generated for this bounty; no copied code or art.

## Run

```sh
python3 main.py
```

Copies `artwork.png` to `/output/artwork.png` (and `/output/entry.png`),
verifying the PNG signature and 1024x1024 IHDR dimensions with the standard
library only. If `/output` is unwritable it falls back to `./output/` beside
`main.py`.

Verification: `python3 main.py` (any cwd) walks every PNG chunk CRC (13
chunks: IHDR, PLTE, IDATx10, IEND), checks 1024x1024, 8-bit depth, and the
1 MiB cap, copies to `/output/artwork.png` + `/output/entry.png`, and
SHA-256-verifies both copies. `python3 main.py --self-test` additionally
proves a deliberately corrupted copy is rejected by the CRC check.
