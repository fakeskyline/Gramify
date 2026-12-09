from setuptools import Extension, setup
setup(ext_modules=[Extension("gramify._native", ["native/cpp/fastpath.cpp"],
                             language="c++", optional=True)])
