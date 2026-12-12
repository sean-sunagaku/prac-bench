set -eo pipefail
ffmpeg -loglevel error -y -i UMBRA.wav -af volume=-2.3dB -metadata title='逆光 / UMBRA' -c:a pcm_s24le GYAKKO.wav
./film | ffmpeg -hide_banner -loglevel error -stats -y -f rawvideo -pix_fmt rgba -s 1920x1080 -framerate 30 -i - -i GYAKKO.wav -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -threads 10 -preset veryfast -crf 17 -af volume=-2dB -c:a aac -b:a 320k -metadata title='逆光 / UMBRA' -movflags +faststart UMBRA.mp4 2>render.log
