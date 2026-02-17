# - Exports: PYTHON_DIR, PYTHON_LIB, PYTHON_INCLUDE_DIRS, PYTHON_CONFIGURED_STAMP and PYTHON_CONFIGURED_STAMP
# - Targets: configure_python

file(REAL_PATH "${CMAKE_CURRENT_LIST_DIR}/../scripts/provision_python.sh" provision_script)
file(REAL_PATH "${CMAKE_CURRENT_LIST_DIR}/../scripts/python_version.txt" python_version_file)

# get python version
file(READ "${python_version_file}" python_version)
string(STRIP "${python_version}" python_version)
if(NOT python_version MATCHES "^[0-9]+\\.[0-9]+\\.[0-9]+$")
	message(FATAL_ERROR "invalid python version format: '${python_version}'")
endif()
# extract python abi version
string(REGEX MATCH "^[0-9]+\.[0-9]+" python_abi_version "${python_version}")

file(REAL_PATH "${CMAKE_CURRENT_LIST_DIR}/../vendor/Python-${python_version}" python_dir)

# Exports
set(PYTHON_DIR ${python_dir})
set(PYTHON_LIB "${PYTHON_DIR}/lib/libpython${python_abi_version}.a")
set(PYTHON_INCLUDE_DIRS "${PYTHON_DIR}/include" "${PYTHON_DIR}/include/python${python_abi_version}")
set(PYTHON_CONFIGURED_STAMP "${PYTHON_DIR}/.configured.stamp")
set(FROZEN_TRANSLATOR_HEADER "${CMAKE_SOURCE_DIR}/include/rosetta/translator.h")

# Command: run provision script to deploy the Python environment
add_custom_command( 
	OUTPUT "${FROZEN_TRANSLATOR_HEADER}" "${PYTHON_CONFIGURED_STAMP}"
	COMMAND bash ${provision_script}
	COMMAND ${CMAKE_COMMAND} -E touch "${PYTHON_CONFIGURED_STAMP}"
	DEPENDS ${python_version_file} ${provision_script} "${CMAKE_SOURCE_DIR}/python/translator/context.py" 
		"${CMAKE_SOURCE_DIR}/python/translator/translator.py"
	COMMENT "Provisioning for Python ${python_version}"
	VERBATIM
)

# Target: provision_python - provisions the Python environment
if(NOT TARGET provision_python)
	add_custom_target(provision_python ALL DEPENDS "${PYTHON_CONFIGURED_STAMP}" "${FROZEN_TRANSLATOR_HEADER}")
endif()
