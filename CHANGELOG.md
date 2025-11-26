# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **min_segment_id parameter**: New optional parameter for `waterz.agglomerate()` to specify the minimum segment ID value (default: 1). This allows generating unique segment IDs across different datasets or tiles by offsetting the starting ID. Border pixels (affinity=0) always remain at ID=0.
  - Python API: `waterz.agglomerate(..., min_segment_id=1)`
  - Cython interface: propagates through `agglomerate.pyx` and `__initialize()`
  - C++ backend: `initialize()` and `watershed()` now accept `minSegmentId` parameter
  - Test: `tests/test_min_segment_id.py` verifies segment ID offset and border handling
  - Documentation: README.md updated with parameter description and usage examples

### Changed
- Border pixel handling: Pixels where all surrounding affinities are ≤ `aff_threshold_low` (default 0.0001) are now explicitly marked as borders during initial watershed and remain at segment ID=0. This prevents segmentation leakage across explicit voids.
  - Modified `waterz/backend/basic_watershed.hpp` to mark border pixels during watershed
  - Modified `waterz/backend/region_graph.hpp` to skip border pixels in statistics and edge creation
  - Test: `tests/test_border_pixels.py` verifies border handling with comprehensive test cases
  - Documentation: `BORDER_PIXEL_CHANGES.md` documents the border pixel feature

## [0.8] - Previous Release
- Initial watershed and region agglomeration implementation
- Basic affinity graph processing
- Multiple threshold support
- Optional ground truth evaluation
