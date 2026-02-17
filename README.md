# Rosetta

C library for a translation layer between C and Python. It accepts a JSON payload and translates it into a direct call to a frozen Python package.

## TODO list

- code clean up and documentation
- figure out a way to trigger the provision target when translator.py changes. right now you need to change the python version
- Py_DEPRECATED(3.12) PyAPI_DATA(int) Py_DontWriteBytecodeFlag;
