# 흙 플러그인 번역하기.  실행: sh src/build_plugin.sh
D=$(python -c "import mujoco,os; print(os.path.dirname(mujoco.__file__))")
g++ -O2 -shared -fPIC -I "$D/include" \
    src/soil_plugin.cc -o src/libsoil.so \
    -L "$D" -l:$(basename $(ls "$D"/libmujoco.so.*)) \
    -Wl,-rpath,"$D"
echo "src/libsoil.so 완성"
