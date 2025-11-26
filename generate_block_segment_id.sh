#!/bin/bash

# Calculate a 64-bit segment ID with block coordinates encoded
# Bit layout (64 bits total):
#   - Bits 63-56 (8 bits):  idz (block Z coordinate, range: 0-255)
#   - Bits 55-44 (12 bits): idy (block Y coordinate, range: 0-4095)
#   - Bits 43-32 (12 bits): idx (block X coordinate, range: 0-4095)
#   - Bits 31-0  (32 bits): segment_id (local segment ID, range: 0-4294967295)

calculate_min_segment_id() {
    local idz=$1
    local idy=$2
    local idx=$3
    
    # Validate inputs
    if [[ $idz -lt 0 || $idz -gt 255 ]]; then
        echo "Error: idz must be in range [0, 255]" >&2
        return 1
    fi
    
    if [[ $idy -lt 0 || $idy -gt 4095 ]]; then
        echo "Error: idy must be in range [0, 4095]" >&2
        return 1
    fi
    
    if [[ $idx -lt 0 || $idx -gt 4095 ]]; then
        echo "Error: idx must be in range [0, 4095]" >&2
        return 1
    fi
    
    # Shift and combine:
    # idz << 56 | idy << 44 | idx << 32 | 1
    # Note: We start with segment_id=1 (not 0, since 0 is reserved for borders)
    
    local result=$(( (idz << 56) | (idy << 44) | (idx << 32) | 1 ))
    
    echo $result
}

# Example usage function
demo() {
    echo "=== 64-bit Block Segment ID Generator ==="
    echo ""
    echo "Bit layout:"
    echo "  [63:56] = idz (8 bits, Z block coordinate)"
    echo "  [55:44] = idy (12 bits, Y block coordinate)"
    echo "  [43:32] = idx (12 bits, X block coordinate)"
    echo "  [31:0]  = segment_id (32 bits, local segment ID)"
    echo ""
    
    # Example blocks
    echo "Examples:"
    echo ""
    
    echo "Block (0, 0, 0):"
    local id_000=$(calculate_min_segment_id 0 0 0)
    echo "  min_segment_id = $id_000"
    echo "  hex = $(printf '0x%016x' $id_000)"
    echo ""
    
    echo "Block (1, 0, 0):"
    local id_100=$(calculate_min_segment_id 1 0 0)
    echo "  min_segment_id = $id_100"
    echo "  hex = $(printf '0x%016x' $id_100)"
    echo ""
    
    echo "Block (0, 1, 0):"
    local id_010=$(calculate_min_segment_id 0 1 0)
    echo "  min_segment_id = $id_010"
    echo "  hex = $(printf '0x%016x' $id_010)"
    echo ""
    
    echo "Block (0, 0, 1):"
    local id_001=$(calculate_min_segment_id 0 0 1)
    echo "  min_segment_id = $id_001"
    echo "  hex = $(printf '0x%016x' $id_001)"
    echo ""
    
    echo "Block (255, 4095, 4095):"
    local id_max=$(calculate_min_segment_id 255 4095 4095)
    echo "  min_segment_id = $id_max"
    echo "  hex = $(printf '0x%016x' $id_max)"
    echo ""
}

# Function to decode a segment ID back to coordinates
decode_segment_id() {
    local full_id=$1
    
    local segment_id=$(( full_id & 0xFFFFFFFF ))
    local idx=$(( (full_id >> 32) & 0xFFF ))
    local idy=$(( (full_id >> 44) & 0xFFF ))
    local idz=$(( (full_id >> 56) & 0xFF ))
    
    echo "Full ID: $full_id"
    echo "  idz = $idz"
    echo "  idy = $idy"
    echo "  idx = $idx"
    echo "  segment_id = $segment_id"
}

# Main script
if [[ $# -eq 0 ]]; then
    demo
elif [[ $# -eq 1 && "$1" == "decode" ]]; then
    echo "Usage: $0 decode <segment_id>"
    exit 1
elif [[ $# -eq 2 && "$1" == "decode" ]]; then
    decode_segment_id $2
elif [[ $# -eq 3 ]]; then
    calculate_min_segment_id $1 $2 $3
else
    echo "Usage:"
    echo "  $0                    # Show demo with examples"
    echo "  $0 <idz> <idy> <idx>  # Calculate min_segment_id for block"
    echo "  $0 decode <id>        # Decode a full segment ID"
    echo ""
    echo "Constraints:"
    echo "  idz: 0-255 (8 bits)"
    echo "  idy: 0-4095 (12 bits)"
    echo "  idx: 0-4095 (12 bits)"
    exit 1
fi
