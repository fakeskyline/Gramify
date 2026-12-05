#define PY_SSIZE_T_CLEAN
#include <Python.h>
static PyObject* camel_case(PyObject*, PyObject* value) {
    if (!PyUnicode_Check(value)) {
        PyErr_SetString(PyExc_TypeError, "method name must be a string");
        return nullptr;
    }
    PyObject* sep = PyUnicode_FromString("_");
    if (!sep) return nullptr;
    PyObject* parts = PyUnicode_Split(value, sep, -1);
    Py_DECREF(sep);
    if (!parts) return nullptr;
    Py_ssize_t n = PyList_GET_SIZE(parts);
    PyObject* out = PyList_New(n);
    if (!out) { Py_DECREF(parts); return nullptr; }
    for (Py_ssize_t i = 0; i < n; ++i) {
        PyObject* part = PyList_GET_ITEM(parts, i);
        Py_ssize_t len = PyUnicode_GetLength(part);
        if (i == 0 || len == 0) {
            Py_INCREF(part); PyList_SET_ITEM(out, i, part); continue;
        }
        PyObject* first = PyUnicode_Substring(part, 0, 1);
        if (!first) goto error;
        PyObject* upper = PyObject_CallMethod(first, "upper", nullptr);
        Py_DECREF(first);
        if (!upper) goto error;
        PyObject* rest = PyUnicode_Substring(part, 1, len);
        if (!rest) { Py_DECREF(upper); goto error; }
        PyObject* combined = PyUnicode_Concat(upper, rest);
        Py_DECREF(upper); Py_DECREF(rest);
        if (!combined) goto error;
        PyList_SET_ITEM(out, i, combined);
    }
    {
        PyObject* empty = PyUnicode_FromString("");
        if (!empty) goto error;
        PyObject* result = PyUnicode_Join(empty, out);
        Py_DECREF(empty); Py_DECREF(out); Py_DECREF(parts);
        return result;
    }
error:
    Py_DECREF(out); Py_DECREF(parts); return nullptr;
}
static PyMethodDef methods[] = {
    {"camel_case", camel_case, METH_O, "Convert snake_case to camelCase."},
    {nullptr, nullptr, 0, nullptr}
};
static PyModuleDef module = {
    PyModuleDef_HEAD_INIT, "_native", "Optional native helpers for zeed.", -1, methods
};
PyMODINIT_FUNC PyInit__native(void) { return PyModule_Create(&module); }
