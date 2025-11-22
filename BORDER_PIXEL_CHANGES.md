# Border Pixel Segmentation Changes

## Summary

Successfully modified `waterz.agglomerate` to **NOT segment border pixels** where affinity equals 0 (or is below the `aff_threshold_low` parameter). These pixels now remain as background with segment ID = 0.

## Changes Made

### 1. Created New Branch
- Branch name: `no-segment-borders`
- Current commit: 708b4d1

### 2. Modified `waterz/backend/basic_watershed.hpp`
**Key Change**: During the initial watershed segmentation, pixels where ALL surrounding affinities are at or below the `low` threshold are now explicitly marked as border pixels.

```cpp
// Old behavior: pixels with m <= low had id=0 but could still be assigned later
if ( m > low ) {
    // assign direction masks
}

// New behavior: explicitly mark as permanent border
if ( m > low ) {
    // assign direction masks  
} else {
    // Mark as border pixel (should not be segmented)
    id = traits::high_bit;
}
```

During the main watershed loop, these pre-marked border pixels are now skipped:
```cpp
// Skip pixels that were already marked as borders (affinity=0)
if ( seg_raw[idx] == traits::high_bit ) {
    ++counts[0];
    continue;
}
```

After the final cleanup (masking operation), border pixels end up with ID = 0.

### 3. Modified `waterz/backend/region_graph.hpp`
**Key Changes**:
- Skip border pixels (ID=0) when tracking statistics: only actual segments are counted
- Prevent edges from being created between border pixels and segments
- Ensure affinities involving border pixels are not added to the region graph

```cpp
// Only track statistics for actual segments, not border pixels (ID=0)
if (id1 != 0) {
    statisticsProvider.addVoxel(id1, p[2], p[1], p[0]);
}

// Skip edges involving border pixels (ID=0)
if (id1 != id2 && id1 != 0 && id2 != 0) {
    auto mm = std::minmax(id1, id2);
    affinities[mm.first][mm.second].push_back(aff[d][p[0]][p[1]][p[2]]);
}
```

### 4. Added Comprehensive Tests
Created `tests/test_border_pixels.py` with two test cases:

1. **test_border_pixels_not_segmented**: Creates two separate regions with high affinities, surrounded by zero-affinity border regions. Verifies that border pixels remain with ID=0.

2. **test_border_pixels_with_zero_affinity_everywhere**: Creates isolated regions in opposite corners of a volume with everything else having zero affinity. Verifies the center and all intermediate pixels are marked as borders.

## Test Results

All tests pass:
```
tests/test_border_pixels.py::test_border_pixels_not_segmented PASSED
tests/test_border_pixels.py::test_border_pixels_with_zero_affinity_everywhere PASSED  
tests/test_evaluate.py::test_evaluate PASSED

3 passed, 2 warnings in 0.30s
```

## How It Works

1. **Initial Watershed**: 
   - For each pixel, check the maximum affinity among all 6 neighbors (±x, ±y, ±z)
   - If max affinity ≤ `aff_threshold_low` (default 0.0001), mark as border (ID=0)
   - Otherwise, proceed with normal watershed segmentation

2. **Region Graph Building**:
   - Skip border pixels when computing region statistics
   - Don't create edges involving border pixels
   - Border pixels effectively become "voids" that separate regions

## Usage

No API changes required. Border pixels are automatically handled:

```python
import waterz
import numpy as np

# affinities shape: [3, depth, height, width]
# Channels: [z-direction, y-direction, x-direction]
affinities = ...

# Set affinities to 0 where you want borders
affinities[:, border_locations] = 0.0

# Run segmentation - border pixels will have ID=0
thresholds = [0.5, 0.7, 0.9]
segmentations = waterz.agglomerate(affinities, thresholds)

for seg in segmentations:
    # seg will contain:
    # - 0 for border pixels (where all surrounding affinities were ≤ threshold_low)
    # - 1, 2, 3, ... for actual segments
    pass
```

## Benefits

1. **Clean Boundaries**: Explicitly separates regions with zero-affinity borders
2. **No Leakage**: Border pixels cannot be assigned to neighboring regions
3. **Backward Compatible**: Existing code continues to work; only affects pixels with very low affinities
4. **Statistically Sound**: Border pixels are excluded from region statistics

## Notes

- The default `aff_threshold_low=0.0001` means affinities must be > 0.0001 to avoid being marked as borders
- You can adjust this threshold when calling `agglomerate()` if needed
- Border pixels will appear as ID=0 in the final segmentation
- This is useful for explicitly marking boundaries between objects in instance segmentation tasks
