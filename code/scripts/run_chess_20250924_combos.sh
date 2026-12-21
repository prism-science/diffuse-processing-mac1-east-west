#!/bin/bash

set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
REPO_ROOT="$(cd -- "$SCRIPT_DIR/../.." &>/dev/null && pwd)"

# load site configuration variables:
# project_directory, dials_nproc, mdx2_nproc
source "$REPO_ROOT/code/utils/load_site_config.sh"

RAW_DATA="$REPO_ROOT/inputs/raw/"
SUBDIR="mac1-east-west/chess_20250924/"
PROJECT_ROOT="$project_directory/$SUBDIR"

# Compare maps with different numbers of crystals (from chess_20250924)
while read -r combo; do
    (
        IFS='+' read -ra samples <<< "$combo"
        corrected=()
        scales=()
        for sample in "${samples[@]}"; do
            corrected+=("../../../$sample/mdx2/corrected.nxs")
            scales+=("../../../$sample/mdx2/scales.nxs")
        done

        mkdir -p "$PROJECT_ROOT/combos/$combo/mdx2"
        cd "$PROJECT_ROOT/combos/$combo/mdx2"
        mdx2.merge "${corrected[@]}" --scale "${scales[@]}"
        mdx2.report --template map_statistics merged.nxs
        mdx2.report --template visualization merged.nxs
    )
done <<EOF
mac1_2
mac1_3
mac1_5
mac1_2+mac1_3
mac1_2+mac1_5
mac1_3+mac1_5
mac1_2+mac1_3+mac1_5
EOF