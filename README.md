[![Build Status](https://travis-ci.org/jingpengw/waterz.svg?branch=master)](https://travis-ci.org/jingpengw/waterz)
[![PyPI version](https://badge.fury.io/py/waterz.svg)](https://badge.fury.io/py/waterz)

<!--
    the coerage is not working on c++ code, so the coverage is 0 now!
    [![Coverage Status](https://coveralls.io/repos/github/jingpengw/waterz/badge.svg?branch=master)](https://coveralls.io/github/jingpengw/waterz?branch=master)
-->

# waterz

Pronounced *water-zed*. A simple watershed and region agglomeration library for
affinity graphs.

Based on the watershed implementation of [Aleksandar Zlateski](https://bitbucket.org/poozh/watershed) and [Chandan Singh](https://github.com/TuragaLab/zwatershed).

# Installation

Install c++ dependencies:

```
sudo apt install libboost-dev
```

Install from PyPI

```
pip install waterz
```

install from local version

```
pip install .
```

# Usage

```
import waterz
import numpy as np

# affinities is a [3,depth,height,width] numpy array of float32
affinities = ...

thresholds = [0, 100, 200]

segmentations = waterz.agglomerate(affinities, thresholds)

## Parameters of `waterz.agglomerate`

- affs: float32 array shaped [3, D, H, W] with affinities in z, y, x.
- thresholds: list of thresholds to produce segmentations for.
- gt: optional uint32 ground-truth volume [D, H, W].
- fragments: optional uint64 fragments volume; skip initial watershed when given.
- aff_threshold_low: float (default 0.0001). Affinities ≤ this are treated as borders in the initial watershed.
- aff_threshold_high: float (default 0.9999).
- return_merge_history: bool.
- return_region_graph: bool.
- scoring_function: string, advanced.
- discretize_queue: int, advanced.
- force_rebuild: bool, development.
- min_segment_id: int (default 1). Minimum non-zero segment ID to use. Useful to ensure unique IDs across datasets or tiles. Border pixels remain 0.

### Example: ensure globally unique IDs with `min_segment_id`

```python
import numpy as np
import waterz as wz

# Suppose you tile a volume and want unique segment IDs per tile
tile_affs = np.zeros((3, 5, 5, 5), dtype=np.float32)
# ... fill affinities ...

base_id = 100  # start IDs at 100 for this tile
seg = next(wz.agglomerate(tile_affs, [0.5], min_segment_id=base_id))

assert (seg[seg > 0] >= base_id).all()
```

### Border pixels are kept as 0

Pixels whose local max affinity is ≤ `aff_threshold_low` are treated as borders during the initial watershed and remain label 0. This prevents leakage across explicit voids. Set zeros in `affs` where you want borders.
```

# Development
## Release to pypi
We use travis to create release

upgrade the version number in the `setup.py` file, then
```
git tag v0.9.5
git push origin v0.9.5
```
the travis build system will get a `TRAVIS_TAG` variable, and triger the `twine upload` command.
