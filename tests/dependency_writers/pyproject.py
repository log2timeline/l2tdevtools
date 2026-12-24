#!/usr/bin/env python3
"""Tests for the setup configuration and script file writers."""

import os
import unittest

from l2tdevtools import dependencies
from l2tdevtools import project_config
from l2tdevtools.dependency_writers import pyproject
from l2tdevtools.helpers import project
from tests import test_lib


class PyprojectTomlWriterTest(test_lib.BaseTestCase):
    """Tests the pyproject.toml configuration file writer."""

    def testInitialize(self):
        """Tests that the writer can be initialized."""
        l2tdevtools_path = "/fake/l2tdevtools/"
        project_definition = project.ProjectHelper(l2tdevtools_path)
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        test_dependencies_file = self._GetTestFilePath(["test_dependencies.ini"])
        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file,
            test_dependencies_file=test_dependencies_file,
        )

        writer = pyproject.PyprojectTomlWriter(
            l2tdevtools_path, project_definition, dependency_helper
        )
        self.assertIsNotNone(writer)

    def testWriteOptionalDependencies(self):
        """Tests the Write function with optional dependencies."""
        l2tdevtools_path = os.getcwd()
        project_definition = project_config.ProjectDefinition()
        project_definition.description_long = "Test project description."
        project_definition.description_short = "Test project"
        project_definition.homepage_url = "https://github.com/log2timeline/dfvfs"
        project_definition.maintainer = (
            "Log2Timeline maintainers <log2timeline-maintainers@googlegroups.com>"
        )
        project_definition.name = "dfvfs"
        project_definition.name_description = "dfVFS"
        project_definition.status = "alpha"

        with test_lib.TempDirectory() as temp_directory:
            dependencies_file = os.path.join(temp_directory, "dependencies.ini")
            with open(dependencies_file, "w", encoding="utf-8") as file_object:
                file_object.write(
                    "[pykeramics]\n"
                    "dpkg_name: python3-keramics\n"
                    "is_optional: true\n"
                    "minimum_version: 0.0.1\n"
                    "pypi_name: pykeramics\n"
                    "\n"
                    "[xattr]\n"
                    "dpkg_name: python3-xattr\n"
                    "is_optional: true\n"
                    "minimum_version: 0.7.2\n"
                    "pypi_name: xattr\n"
                    "\n"
                    "[yaml]\n"
                    "minimum_version: 3.10\n"
                    "pypi_name: PyYAML\n"
                )

            dependency_helper = dependencies.DependencyHelper(
                dependencies_file=dependencies_file
            )
            writer = pyproject.PyprojectTomlWriter(
                l2tdevtools_path, project_definition, dependency_helper
            )

            current_working_directory = os.getcwd()
            try:
                os.chdir(temp_directory)
                with open("pyproject.toml", "w", encoding="utf-8") as file_object:
                    file_object.write('[project]\nrequires-python = ">=3.10"\n')

                writer.Write()

                with open("pyproject.toml", "r", encoding="utf-8") as file_object:
                    file_content = file_object.read()
            finally:
                os.chdir(current_working_directory)

        self.assertIn('dependencies = [\n    "PyYAML >= 3.10",\n]\n', file_content)
        self.assertIn(
            "[project.optional-dependencies]\n"
            "all = [\n"
            '    "pykeramics >= 0.0.1",\n'
            '    "xattr >= 0.7.2 ; platform_system != \\"Windows\\"",\n'
            "]\n"
            'keramics = ["pykeramics >= 0.0.1"]\n'
            'xattr = ["xattr >= 0.7.2 ; platform_system != \\"Windows\\""]\n',
            file_content,
        )


if __name__ == "__main__":
    unittest.main()
