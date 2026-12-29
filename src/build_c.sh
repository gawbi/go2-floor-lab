# C 파일 네 개를 파이썬이 부를 수 있게 번역하기
# 실행: sh src/build_c.sh   (이 폴더의 위에서)
set -e
F="-O3 -march=native -shared -fPIC"
gcc $F -ffast-math src/mpm.c -o src/libmpm.so -lm
gcc $F -ffast-math src/rft.c -o src/librft.so -lm
gcc $F -ffast-math src/trace.c -o src/libtrace.so -lm
gcc $F src/raster.c -o src/libraster.so -lm
echo "번역 끝: mpm, rft, trace, raster"
