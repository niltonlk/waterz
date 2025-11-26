#!/usr/bin/env python
"""
Debug script to check if border pixels are properly handled.
"""

import numpy as np
import waterz as wz


def test_simple_border():
    """Create a very simple case with clear borders."""
    
    # Create a tiny 3x3x3 volume
    shape = (3, 3, 3)
    
    # All affinities start at 0 (borders everywhere)
    affs = np.zeros((3,) + shape, dtype=np.float32)
    
    # Create ONE single pixel region at (1,1,1) with high internal affinities
    # But keep all connections to neighbors at 0
    
    # Actually, let's create a 2x2x2 cube in one corner
    # Top-left corner: (0-1, 0-1, 0-1)
    affs[0, 1, 0:2, 0:2] = 0.9  # z-direction: connect z=0 to z=1
    affs[1, 0:2, 1, 0:2] = 0.9  # y-direction: connect y=0 to y=1
    affs[2, 0:2, 0:2, 1] = 0.9  # x-direction: connect x=0 to x=1
    
    print("Affinity array shape:", affs.shape)
    print("\nNon-zero affinities count:", np.sum(affs > 0))
    print("Total affinity values:", affs.size)
    
    print("\n" + "="*60)
    print("Running segmentation...")
    print("="*60)
    
    # Use very low threshold to ensure 0 is below it
    thresholds = [0.5]
    segmentations = list(wz.agglomerate(
        affs, 
        thresholds,
        aff_threshold_low=0.0001,  # Default threshold
        aff_threshold_high=0.9999
    ))
    
    seg = segmentations[0]
    
    print("\n" + "="*60)
    print("Results:")
    print("="*60)
    print(f"Segmentation shape: {seg.shape}")
    print(f"Unique IDs: {np.unique(seg)}")
    print(f"Border pixels (ID=0): {np.sum(seg == 0)}")
    print(f"Percentage borders: {100*np.sum(seg == 0)/seg.size:.1f}%")
    
    # Print the full segmentation
    print("\n" + "="*60)
    print("Full 3D segmentation:")
    print("="*60)
    for z in range(3):
        print(f"\nZ={z}:")
        print(seg[z])
    
    print("\n" + "="*60)
    print("Expected behavior:")
    print("="*60)
    print("- Pixels (0-1, 0-1, 0-1) should be segment 1 or 2")
    print("- All other pixels should be 0 (borders)")
    
    # Check specific pixels
    print("\n" + "="*60)
    print("Checking specific pixels:")
    print("="*60)
    
    # Center pixel (1,1,1) is PART of the 2x2x2 cube! It has high affinities to (0,1,1), (1,0,1), (1,1,0)
    center = seg[1, 1, 1]
    print(f"Center pixel (1,1,1): {center} - {'PASS' if center > 0 else 'FAIL (should be > 0, part of cube)'}")
    
    # Corner pixel (0,0,0) should be part of segment
    corner = seg[0, 0, 0]
    print(f"Corner pixel (0,0,0): {corner} - {'PASS' if corner > 0 else 'FAIL (should be > 0)'}")
    
    # Edge pixels should be borders
    edge1 = seg[2, 2, 2]
    print(f"Far corner (2,2,2): {edge1} - {'PASS' if edge1 == 0 else 'FAIL (should be 0)'}")
    
    edge2 = seg[0, 2, 0]
    print(f"Edge pixel (0,2,0): {edge2} - {'PASS' if edge2 == 0 else 'FAIL (should be 0)'}")
    
    edge3 = seg[1, 2, 1]
    print(f"Edge pixel (1,2,1): {edge3} - {'PASS' if edge3 == 0 else 'FAIL (should be 0)'}")
    
    return seg


def test_check_affinity_threshold():
    """Test with explicit zero affinities."""
    
    print("\n" + "="*80)
    print("TEST: Explicit zero affinity check")
    print("="*80)
    
    shape = (2, 2, 2)
    affs = np.zeros((3,) + shape, dtype=np.float32)
    
    # Set ONE connection to high value
    affs[2, 0, 0, 1] = 0.9  # x-direction connection between (0,0,0) and (0,0,1)
    
    print(f"\nOnly ONE affinity is non-zero: affs[2, 0, 0, 1] = 0.9")
    print("All other affinities are exactly 0.0")
    
    thresholds = [0.5]
    segmentations = list(wz.agglomerate(
        affs, 
        thresholds,
        aff_threshold_low=0.0001
    ))
    
    seg = segmentations[0]
    
    print(f"\nSegmentation result:")
    for z in range(2):
        print(f"Z={z}: {seg[z]}")
    
    print(f"\nUnique IDs: {np.unique(seg)}")
    print(f"Border count: {np.sum(seg == 0)}")
    
    # Pixels (0,0,0) and (0,0,1) should be connected
    # All others should be borders
    expected_borders = 6  # Out of 8 pixels
    actual_borders = np.sum(seg == 0)
    
    print(f"\nExpected ~{expected_borders} borders, got {actual_borders}")
    
    return seg


if __name__ == "__main__":
    print("="*80)
    print("BORDER PIXEL DEBUG TEST")
    print("="*80)
    
    seg1 = test_simple_border()
    seg2 = test_check_affinity_threshold()
    
    print("\n" + "="*80)
    print("DEBUG COMPLETE")
    print("="*80)
