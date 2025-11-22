#!/usr/bin/env python
"""
Example demonstrating border pixel handling in waterz.

This script creates a simple test case showing how pixels with zero
affinity are kept as border pixels (ID=0) and not assigned to segments.
"""

import numpy as np
import waterz as wz


def create_example_affinities():
    """
    Create a simple 2D example (extended to 3D) with clear borders.
    
    The pattern:
    - Two regions of high affinity (0.9) in opposite corners
    - Zero affinity borders separating them
    """
    shape = (5, 7, 7)  # (depth, height, width)
    
    # Start with all zeros (borders everywhere)
    affs = np.zeros((3,) + shape, dtype=np.float32)
    
    # Region 1: Top-left corner (z=1-2, y=1-3, x=1-3)
    # Create internal connections with high affinity
    affs[0, 2, 1:4, 1:4] = 0.9  # z-direction: connect z=1 to z=2
    affs[1, 1:3, 2:4, 1:4] = 0.9  # y-direction: connect rows
    affs[2, 1:3, 1:4, 2:4] = 0.9  # x-direction: connect columns
    
    # Region 2: Bottom-right corner (z=3-4, y=4-6, x=4-6)
    affs[0, 4, 4:7, 4:7] = 0.9  # z-direction: connect z=3 to z=4
    affs[1, 3:5, 5:7, 4:7] = 0.9  # y-direction: connect rows
    affs[2, 3:5, 4:7, 5:7] = 0.9  # x-direction: connect columns
    
    return affs


def print_segmentation_slice(seg, z_slice):
    """Print a 2D slice of the segmentation with visual formatting."""
    print(f"\nSegmentation at z={z_slice}:")
    print("=" * 30)
    slice_2d = seg[z_slice]
    for row in slice_2d:
        print(" ".join(f"{val:2d}" if val > 0 else " ." for val in row))
    print("=" * 30)
    print("Legend: . = border (ID=0), numbers = segment IDs")


def main():
    print("=" * 60)
    print("Waterz Border Pixel Example")
    print("=" * 60)
    
    # Create example affinities
    print("\nCreating example affinities with two separate regions...")
    affs = create_example_affinities()
    
    print(f"Affinity shape: {affs.shape}")
    print(f"Non-zero affinities: {np.sum(affs > 0)} out of {affs.size} total")
    
    # Run segmentation
    print("\nRunning waterz.agglomerate...")
    thresholds = [0.5]
    segmentations = list(wz.agglomerate(
        affs, 
        thresholds,
        aff_threshold_low=0.0001
    ))
    
    seg = segmentations[0]
    
    # Print statistics
    print("\n" + "=" * 60)
    print("Results:")
    print("=" * 60)
    print(f"Segmentation shape: {seg.shape}")
    print(f"Unique segment IDs: {np.unique(seg)}")
    print(f"Number of segments: {len(np.unique(seg)) - 1}")  # Exclude background
    print(f"Border pixels (ID=0): {np.sum(seg == 0)} ({100*np.sum(seg == 0)/seg.size:.1f}%)")
    
    # Print slices
    for z in [1, 2, 3]:
        print_segmentation_slice(seg, z)
    
    print("\n" + "=" * 60)
    print("Observations:")
    print("=" * 60)
    print("1. Pixels with zero affinity are marked as borders (shown as '.')")
    print("2. Two separate segments are created (IDs 1 and 2)")
    print("3. Border pixels separate the segments and are not assigned to either")
    print("4. This prevents 'leakage' between distinct objects")
    print("=" * 60)
    
    return seg


if __name__ == "__main__":
    seg = main()
