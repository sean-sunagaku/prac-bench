set -e
ffmpeg -v error -y -i preview/picture.mp4 -i preview/score.wav -c:v copy -af volume=-3.8dB -c:a aac -b:a 320k -movflags +faststart -metadata title=UMBRA UMBRA.mp4
ffmpeg -v error -y -ss 13.25 -i UMBRA.mp4 -frames:v 1 -q:v 2 UMBRA.jpg
