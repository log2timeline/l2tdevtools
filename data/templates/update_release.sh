#!/bin/bash
#
# Script that makes changes in preparation of a new release, such as updating
# the version and documentation.

VERSION=$$(date -u +"%Y%m%d")

# Update the Python module version.
sed "s/__version__ = \"[0-9]*\"/__version__ = \"$${VERSION}\"/" -i ${python_module_name}/__init__.py

# Update the version in the pyproject configuration.
sed "s/version = \"[0-9]*\"/version = \"$${VERSION}\"/" -i pyproject.toml
