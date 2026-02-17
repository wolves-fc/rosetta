#pragma once

#include <stddef.h>

/**
 * @file rosetta.h
 * @brief API for translating a message between C and Python.
 */

/**
 * @enum RosettaStatus
 * @brief Status codes returned by Rosetta APIs.
 */
typedef enum
{
	ROSETTA_OK = 0,
	ROSETTA_ERR_INVALID_ARG = 1,
	ROSETTA_ERR_PYTHON = 2,
	ROSETTA_ERR_IMPORT = 3,
	ROSETTA_ERR_CALL = 4,
	ROSETTA_ERR_INTERNAL = 5
} RosettaStatus;

/**
 * @brief Perform a single translation by invoking translator.translate(JSON, modules_directory).
 *
 * @param json_request A UTF-8 JSON string describing the call (module, version, method, args).
 * @param modules_directory Absolute path to modules directory.
 * @return RosettaStatus ROSETTA_OK on success, otherwise an error code.
 *
 * @note This function does not return the Python result. It only reports success/failure.
 */
RosettaStatus rosetta_translate(const char *json_request, const char *modules_directory);
