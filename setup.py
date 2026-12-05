from setuptools import Extension, setup
setup(ext_modules=[Extension("zeed._native", ["native/cpp/fastpath.cpp"],
                             language="c++", optional=True)])
