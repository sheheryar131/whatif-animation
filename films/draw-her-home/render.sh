set -e
g++ -shared -O3 -ffast-math -fPIC sea.cpp -o sea.so
python film.py 1080
for i in {0..11};do echo "file '/tmp/t$i.mp4'";done >/tmp/cuts.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/cuts.txt -c copy -movflags +faststart Draw-Her-Home.mp4
