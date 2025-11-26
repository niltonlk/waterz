import numpy as np
import waterz as wz

def test_min_segment_id():
    shape = (5, 5, 5)
    affs = np.zeros((3,) + shape, dtype=np.float32)
    affs[0, 1, 0:2, 0:2] = 0.9
    affs[1, 0:2, 1, 0:2] = 0.9
    affs[2, 0:2, 0:2, 1] = 0.9

    min_id = 100
    seg = list(wz.agglomerate(affs, [0.5], min_segment_id=min_id))[0]
    unique_ids = np.unique(seg)
    print('Unique IDs:', unique_ids)
    print('Border pixels (ID=0):', np.sum(seg == 0))
    print('Min segment ID:', min_id)
    assert min_id in unique_ids, f"Expected min_segment_id {min_id} in output, got {unique_ids}"
    assert np.all((seg[seg > 0] >= min_id)), "All segment IDs should be >= min_segment_id"
    print('Test PASSED!')

if __name__ == "__main__":
    test_min_segment_id()
