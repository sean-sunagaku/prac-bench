set -eo pipefail
./render 640 268 0 840 45 | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgba -s 640x268 -i - -vf 'scale=400:-2,tile=3x7' -frames:v 1 preview/sheet.jpg
