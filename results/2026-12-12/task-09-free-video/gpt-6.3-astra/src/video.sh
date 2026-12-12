set -eo pipefail
swiftc -O src/main.swift -o render
./render 3840 1608 0 840 1 | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgba -s 3840x1608 -framerate 30 -i - -vf 'scale=1920:804:flags=lanczos:out_color_matrix=bt709,format=yuv420p' -c:v libx264 -preset fast -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 preview/picture.mp4
