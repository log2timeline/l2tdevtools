#!/usr/bin/env python3
"""Tests for the tox.ini writer."""

import os
import unittest

from l2tdevtools import dependencies
from l2tdevtools import project_config
from l2tdevtools.dependency_writers import tox_ini
from l2tdevtools.helpers import project
from tests import test_lib


class ToxIniWriterTest(test_lib.BaseTestCase):
    """Tests the tox.ini writer."""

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

        writer = tox_ini.ToxIniWriter(
            l2tdevtools_path, project_definition, dependency_helper
        )
        self.assertIsNotNone(writer)

    def testWrite(self):
        """Tests the Write function with and without optional dependencies."""
        l2tdevtools_path = os.getcwd()
        project_definition = project_config.ProjectDefinition()
        project_definition.name = "dfvfs"

        with test_lib.TempDirectory() as temp_directory:
            dependencies_file = os.path.join(temp_directory, "dependencies.ini")
            with open(dependencies_file, "w", encoding="utf-8") as file_object:
                file_object.write(
                    "[xattr]\n"
                    "dpkg_name: python3-xattr\n"
                    "is_optional: true\n"
                    "minimum_version: 0.7.2\n"
                    "pypi_name: xattr\n"
                )

            dependency_helper = dependencies.DependencyHelper(
                dependencies_file=dependencies_file
            )
            writer = tox_ini.ToxIniWriter(
                l2tdevtools_path, project_definition, dependency_helper
            )

            current_working_directory = os.getcwd()
            try:
                os.chdir(temp_directory)
                os.makedirs("dfvfs")
                os.makedirs("tests")
                with open("run_tests.py", "w", encoding="utf-8") as file_object:
                    file_object.write("--fail-unless-has-test-file\n")

                writer.Write()

                with open("tox.ini", "r", encoding="utf-8") as file_object:
                    file_content = file_object.read()
            finally:
                os.chdir(current_working_directory)

        self.assertIn("[testenv]\ndownload = True\nextras = all\n", file_content)
        self.assertIn("  PIP_CACHE_DIR\n  PKG_CONFIG_PATH\n", file_content)
        self.assertIn("python run_tests.py --fail-unless-has-test-file\n", file_content)
        self.assertIn("[testenv:black]\nskip_install = True\nextras =\n", file_content)
        self.assertIn("[testenv:pylint]\nextras = all\npip_pre = True\n", file_content)
        self.assertNotIn("skipsdist", file_content)

        # Without optional dependencies or --fail-unless-has-test-file.
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )
        writer = tox_ini.ToxIniWriter(
            l2tdevtools_path, project_definition, dependency_helper
        )

        with test_lib.TempDirectory() as temp_directory:
            current_working_directory = os.getcwd()
            try:
                os.chdir(temp_directory)
                writer.Write()

                with open("tox.ini", "r", encoding="utf-8") as file_object:
                    file_content = file_object.read()
            finally:
                os.chdir(current_working_directory)

        self.assertNotIn("extras =", file_content)
        self.assertNotIn("--fail-unless-has-test-file", file_content)
        self.assertIn(
            "[testenv:black]\nskip_install = True\npip_pre = True\n", file_content
        )
        self.assertNotIn("[testenv:benchmark]", file_content)

        # With test dependencies and benchmarks.
        with test_lib.TempDirectory() as temp_directory:
            test_dependencies_file = os.path.join(
                temp_directory, "test_dependencies.ini"
            )
            with open(test_dependencies_file, "w", encoding="utf-8") as file_object:
                file_object.write(
                    "[fakeredis]\n"
                    "is_optional: true\n"
                    "minimum_version: 1.4.1\n"
                    "\n"
                    "[pbr]\n"
                    "minimum_version: 4.2.0\n"
                )

            dependency_helper = dependencies.DependencyHelper(
                dependencies_file=dependencies_file,
                test_dependencies_file=test_dependencies_file,
            )
            writer = tox_ini.ToxIniWriter(
                l2tdevtools_path, project_definition, dependency_helper
            )

            current_working_directory = os.getcwd()
            try:
                os.chdir(temp_directory)
                os.makedirs("benchmarks")
                os.makedirs("tests")
                writer.Write()

                with open("tox.ini", "r", encoding="utf-8") as file_object:
                    file_content = file_object.read()
            finally:
                os.chdir(current_working_directory)

        self.assertIn(
            (
                "  coverage: coverage\n"
                "  coverage: pbr >= 4.2.0\n"
                "  py3{10,11,12,13,14,15}: pbr >= 4.2.0\n"
                "  wheel:\n"
            ),
            file_content,
        )
        self.assertIn(
            (
                "[testenv:benchmark]\n"
                "deps =\n"
                "  pbr >= 4.2.0\n"
                "  pytest-benchmark\n"
                "commands =\n"
                "  python -m pytest benchmarks\n"
            ),
            file_content,
        )
        self.assertNotIn("fakeredis", file_content)
        self.assertIn("  pylint --rcfile=.pylintrc benchmarks tests\n", file_content)


if __name__ == "__main__":
    unittest.main()
