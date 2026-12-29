# C++ 흙을 파이썬이 부를 수 있게 만들기
MJ=$(python -c "import mujoco, os; print(os.path.dirname(mujoco.__file__))")
LIB=$(ls $MJ/libmujoco.so* | head -1)
g++ -O3 -std=c++17 -shared -fPIC src/soil_cpp.cpp \
    $(python -m pybind11 --includes) -I$MJ/include \
    $LIB -Wl,-rpath,$MJ \
    -o src/soil_cpp$(python -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")
