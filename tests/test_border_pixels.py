import numpy as np
import waterz as wz


def test_border_pixels_not_segmented():
    """
    Test that pixels with affinity=0 (borders) are not assigned to any segment.
    They should remain as background with ID=0.
    """
    # Create a simple 3D volume: 7x7x7
    shape = (7, 7, 7)
    
    # Create affinities - start with all zeros
    affs = np.zeros((3,) + shape, dtype=np.float32)
    
    # Create two separate regions with high affinities
    # Region 1: corner (0-2, 0-2, 0-2)
    affs[0, 1:3, 0:3, 0:3] = 0.9  # z-direction connections
    affs[1, 0:3, 1:3, 0:3] = 0.9  # y-direction connections  
    affs[2, 0:3, 0:3, 1:3] = 0.9  # x-direction connections
    
    # Region 2: opposite corner (4-6, 4-6, 4-6)
    affs[0, 5:7, 4:7, 4:7] = 0.9  # z-direction connections
    affs[1, 4:7, 5:7, 4:7] = 0.9  # y-direction connections
    affs[2, 4:7, 4:7, 5:7] = 0.9  # x-direction connections
    
    # Run agglomeration with a low threshold
    thresholds = [0.5]
    
    segmentations = list(wz.agglomerate(affs, thresholds, aff_threshold_low=0.0001))
    
    assert len(segmentations) == 1
    seg = segmentations[0]
    
    print("Segmentation shape:", seg.shape)
    print("Unique segment IDs:", np.unique(seg))
    print("Number of border pixels (ID=0):", np.sum(seg == 0))
    
    # Check that we have some border pixels
    # Pixels where all surrounding affinities are 0 should be marked as borders
    border_pixel_count = np.sum(seg == 0)
    
    print(f"\nBorder pixel count: {border_pixel_count}")
    
    # We expect some border pixels to exist (in the middle region)
    assert border_pixel_count > 0, "Expected some border pixels with ID=0"
    
    # The center pixel should definitely be a border
    center = seg[3, 3, 3]
    print(f"Center pixel (3,3,3) value: {center}")
    assert center == 0, f"Expected center pixel to be border (0), but got {center}"
    
    return seg


def test_border_pixels_with_zero_affinity_everywhere():
    """
    Test a pixel that is completely surrounded by zero affinities.
    """
    # Create a simple 5x5x5 volume
    shape = (5, 5, 5)
    
    # Create affinities - start with zeros everywhere
    affs = np.zeros((3,) + shape, dtype=np.float32)
    
    # Set high affinities only in a specific region to create segments
    # Top-left corner cube (0-1, 0-1, 0-1)
    affs[0, 1, 0:2, 0:2] = 0.9  # z-direction connections
    affs[1, 0:2, 1, 0:2] = 0.9  # y-direction connections
    affs[2, 0:2, 0:2, 1] = 0.9  # x-direction connections
    
    # Bottom-right corner cube (3-4, 3-4, 3-4)
    affs[0, 4, 3:5, 3:5] = 0.9  # z-direction connections
    affs[1, 3:5, 4, 3:5] = 0.9  # y-direction connections
    affs[2, 3:5, 3:5, 4] = 0.9  # x-direction connections
    
    thresholds = [0.5]
    segmentations = list(wz.agglomerate(affs, thresholds, aff_threshold_low=0.0001))
    
    seg = segmentations[0]
    
    print("\nTest with isolated regions separated by zero affinity:")
    print("Segmentation shape:", seg.shape)
    print("Unique segment IDs:", np.unique(seg))
    print("Number of border pixels (ID=0):", np.sum(seg == 0))
    
    # The center pixel (2,2,2) should be marked as border (ID=0) since all its affinities are 0
    center_pixel = seg[2, 2, 2]
    print(f"Center pixel (2,2,2) value: {center_pixel}")
    
    # Pixels in the middle region should be borders
    border_count = np.sum(seg == 0)
    print(f"Border pixel count: {border_count}")
    
    assert center_pixel == 0, f"Expected center pixel to be border (0), but got {center_pixel}"
    assert border_count > 0, "Expected some border pixels with ID=0"
    
    return seg


if __name__ == "__main__":
    print("=" * 60)
    print("Testing border pixels not being segmented...")
    print("=" * 60)
    
    seg1 = test_border_pixels_not_segmented()
    print("\n" + "=" * 60)
    print("Test 1 PASSED!")
    print("=" * 60)
    
    print("\n" + "=" * 60)
    print("Testing isolated pixel with zero affinity...")
    print("=" * 60)
    
    seg2 = test_border_pixels_with_zero_affinity_everywhere()
    print("\n" + "=" * 60)
    print("Test 2 PASSED!")
    print("=" * 60)
    
    print("\n" + "=" * 60)
    print("All tests PASSED!")
    print("=" * 60)
