#!/usr/bin/env bash
# Download the Gazebo Fuel models used by the warehouse world into models/fuel/.
#
# The models are licensed by their authors under CC BY-NC 4.0 / CC BY-NC-ND 4.0 (see models/fuel/README.md),
# so they are not stored in this repository. Each download is pinned to a Fuel version and checked
# against a SHA-256 hash, so every machine gets exactly the files the experiments were run with.
#
# Usage: bash tools/fetch_fuel_models.sh [--proxy http://host:port] [--cache DIR] [--force]
#   --proxy  HTTP(S) proxy for curl (curl also honours https_proxy / HTTPS_PROXY)
#   --cache  keep and reuse downloaded zip archives in DIR (or set FUEL_CACHE=DIR)
#   --force  download again even if a model folder already exists
# After downloading, rebuild the package so the models are installed: colcon build --packages-select sim_robot
set -euo pipefail

HERE=$(cd "$(dirname "$0")/.." && pwd)
DEST="$HERE/models/fuel"
BASE=${FUEL_BASE:-https://fuel.gazebosim.org/1.0}   # FUEL_BASE: a mirror with the same layout
CACHE=${FUEL_CACHE:-}
PROXY=()
FORCE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --proxy) PROXY=(-x "$2"); shift 2 ;;
        --cache) CACHE="$2"; shift 2 ;;
        --force) FORCE=1; shift ;;
        -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

# owner | kind | Fuel name | version | SHA-256 of the zip | target in models/fuel
ITEMS=(
    # Warehouse: Fuel re-packaged the zip after v0.1.0 (checked 2026-11-14). Only model.config differs from the pinned zip
    # (<sdf version> 1.7 -> 1.9); model.sdf, meshes and thumbnails are identical, so the pin is updated to the new zip.
    "OpenRobotics|models|Warehouse|1|b7c00445cd0945ca7d3268aa4f25f80c96c80e0c9472e67b96a82a24012b193f|Warehouse"
    "MovAi|models|shelf|1|a33a204af036b5f389af11a1c514aa76fc368750c6dd73868bd0500a9813e679|shelf"
    "MovAi|models|shelf_big|1|d27d7fe1cc7a2886e44cf3d2bbe4190a619153f3263ca04969fe60ddf7a5ff92|shelf_big"
    "MovAi|models|pallet_box_mobile|1|eb70aee8c7c286c7328df5fb4593f1063690cfdc96d35ad077b1170eb45b1854|pallet_box_mobile"
    "MovAi|models|pallet|1|11cb3ae6ed5fb45f52c9274bef34503d1139c38504e5cb04fab77a3748ad75d6|pallet"
    "MovAi|models|cart_model_2|1|a3b1ec6f453703f0fcb80a967af2fa1223a6f33495e738d0ac6bdba6a67e2819|cart_model_2"
    # Only needed to regenerate worlds/warehouse.sdf with tools/make_warehouse_world.py
    "OpenRobotics|worlds|Tugbot in Warehouse|1|fb983046eb27affa81ea9a51fded62c189a4ee57c1da555ffc905224fb8c7047|tugbot_warehouse_orig.sdf"
)

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DEST"
[ -n "$CACHE" ] && mkdir -p "$CACHE"

CURL_PROGRESS=(-sS)
[ -t 2 ] && CURL_PROGRESS=(--progress-bar)

for item in "${ITEMS[@]}"; do
    IFS='|' read -r owner kind name version sha target <<<"$item"
    if [ -e "$DEST/$target" ] && [ "$FORCE" -eq 0 ]; then
        echo "have   $target"
        continue
    fi
    enc=${name// /%20}
    url="$BASE/$owner/$kind/$enc/$version/$enc.zip"
    if [ -n "$CACHE" ]; then
        zip="$CACHE/$target.zip"
    else
        zip="$TMP/$target.zip"
    fi

    need_download=1
    if [ -s "$zip" ]; then
        got=$(sha256sum "$zip" | cut -d' ' -f1)
        if [ "$got" = "$sha" ]; then
            echo "cache  $target ($zip)"
            need_download=0
        else
            echo "warn   cached $zip SHA-256 mismatch, re-downloading" >&2
            rm -f "$zip"
        fi
    fi

    if [ "$need_download" -eq 1 ]; then
        echo "fetch  $owner/$name (v$version)"
        if ! curl -fL "${CURL_PROGRESS[@]}" --retry 2 --retry-delay 2 \
                --connect-timeout 20 --speed-time 30 --speed-limit 1024 -m 300 \
                "${PROXY[@]}" -o "$zip.part" "$url"; then
            rm -f "$zip.part"
            echo "FAIL   $target: download failed ($url)" >&2
            if [ -n "$CACHE" ]; then
                echo "       Put the zip into $CACHE/$target.zip (e.g. from another machine) and run again." >&2
            fi
            echo "       Behind a proxy, run: export https_proxy=http://host:port (or pass --proxy)." >&2
            exit 1
        fi
        mv "$zip.part" "$zip"
        got=$(sha256sum "$zip" | cut -d' ' -f1)
        if [ "$got" != "$sha" ]; then
            rm -f "$zip"
            echo "FAIL   $target: SHA-256 mismatch (got $got)" >&2
            exit 1
        fi
    fi
    if [ "$kind" = models ]; then
        rm -rf "$DEST/$target"
        python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$zip" "$DEST/$target"
    else
        # A world zip holds one .sdf plus thumbnails; keep only the .sdf under the target name
        python3 - "$zip" "$DEST/$target" <<'PY'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
sdf = [n for n in z.namelist() if n.endswith('.sdf')]
if len(sdf) != 1:
    sys.exit(f'expected one .sdf in the world zip, found {sdf}')
with open(sys.argv[2], 'wb') as f:
    f.write(z.read(sdf[0]))
PY
    fi
    echo "ok     $target"
done
echo "Models are in $DEST. Rebuild to install them: colcon build --packages-select sim_robot"
