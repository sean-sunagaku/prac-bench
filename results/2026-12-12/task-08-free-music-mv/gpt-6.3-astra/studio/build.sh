set -eo pipefail
cd "$(dirname "$0")"
uv run --with scipy --with numpy python score.py
swiftc -O film.swift -o film
cp master.metal sky.metal
bash render.sh
cp web.metal sky.metal
bash web.sh
ffmpeg -y -i GYAKKO.wav -af volume=-2dB -c:a libmp3lame -b:a 320k UMBRA.mp3
