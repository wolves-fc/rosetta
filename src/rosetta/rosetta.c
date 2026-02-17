#include <Python.h>
#include <string.h>

#include "rosetta/rosetta.h"
#include "rosetta/translator.h"

/** Helper: fetch and clear the current Python error without printing. */
static void rosetta_suppress_pyerr(void)
{
	PyObject *ptype = NULL, *pvalue = NULL, *ptrace = NULL;
	PyErr_Fetch(&ptype, &pvalue, &ptrace);
	PyErr_Clear();
	Py_XDECREF(ptype);
	Py_XDECREF(pvalue);
	Py_XDECREF(ptrace);
}

RosettaStatus rosetta_translate(const char *json_request, const char *modules_directory)
{
	if (!modules_directory || !json_request)
	{
		return ROSETTA_ERR_INVALID_ARG;
	}

	PyImport_FrozenModules = _PyImport_FrozenModules;

	Py_DontWriteBytecodeFlag = 1;
	Py_Initialize();
	if (!Py_IsInitialized())
	{
		return ROSETTA_ERR_PYTHON;
	}

	RosettaStatus status = ROSETTA_ERR_INTERNAL;

	do
	{
		PyObject *translator = PyImport_ImportModule("translator.translator");
		if (!translator)
		{
			status = ROSETTA_ERR_IMPORT;
			break;
		}
		PyObject *translate_fn = PyObject_GetAttrString(translator, "translate");
		if (!translate_fn || !PyCallable_Check(translate_fn))
		{
			Py_XDECREF(translate_fn);
			Py_DECREF(translator);
			status = ROSETTA_ERR_IMPORT;
			break;
		}

		PyObject *args = PyTuple_New(2);
		if (!args)
		{
			Py_DECREF(translate_fn);
			Py_DECREF(translator);
			status = ROSETTA_ERR_PYTHON;
			break;
		}
		// steals ref
		PyTuple_SetItem(args, 0, PyUnicode_FromString(json_request));
		PyTuple_SetItem(args, 1, PyUnicode_FromString(modules_directory));

		PyObject *result = PyObject_CallObject(translate_fn, args);
		Py_DECREF(args);
		Py_DECREF(translate_fn);
		Py_DECREF(translator);

		if (!result)
		{
			rosetta_suppress_pyerr();
			status = ROSETTA_ERR_CALL;
			break;
		}

		// ignore the actual Python return value
		Py_DECREF(result);

		status = ROSETTA_OK;
	} while (0);

	if (Py_IsInitialized())
	{
		Py_Finalize();
	}
	return status;
}
