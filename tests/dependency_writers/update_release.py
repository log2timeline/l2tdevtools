#!/usr/bin/env python3
"""Tests for the utils/update_release.sh writer."""

import os
import unittest

from l2tdevtools import dependencies
from l2tdevtools import project_config
from l2tdevtools.dependency_writers import update_release
from tests import test_lib


class UpdateReleaseScriptWriterTest(test_lib.BaseTestCase):
    """Tests the utils/update_release.sh writer."""

    def testInitialize(self):
        """Tests that the writer can be initialized."""
        l2tdevtools_path = "/fake/l2tdevtools/"
        project_definition = project_config.ProjectDefinition()
        project_definition.name = "l2tdevtools"
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        test_dependencies_file = self._GetTestFilePath(["test_dependencies.ini"])
        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file,
            test_dependencies_file=test_dependencies_file,
        )

        writer = update_release.UpdateReleaseScriptWriter(
            l2tdevtools_path, project_definition, dependency_helper
        )
        self.assertIsNotNone(writer)

    def testWrite(self):
        """Tests the Write function."""
        l2tdevtools_path = os.getcwd()
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        test_dependencies_file = self._GetTestFilePath(["test_dependencies.ini"])
        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file,
            test_dependencies_file=test_dependencies_file,
        )

        for project_name, expected_module in (
            ("dfvfs", "dfvfs"),
            ("winreg-kb", "winregrc"),
        ):
            project_definition = project_config.ProjectDefinition()
            project_definition.maintainer = (
                "Log2Timeline maintainers "
                "<log2timeline-maintainers@googlegroups.com>"
            )
            project_definition.name = project_name

            writer = update_release.UpdateReleaseScriptWriter(
                l2tdevtools_path, project_definition, dependency_helper
            )

            with test_lib.TempDirectory() as temp_directory:
                current_working_directory = os.getcwd()
                try:
                    os.chdir(temp_directory)
                    os.makedirs(expected_module)
                    os.makedirs(os.path.join("config", "dpkg"))
                    os.makedirs("docs")
                    os.makedirs("tests")
                    os.makedirs("utils")
                    with open("run_tests.py", "w", encoding="utf-8") as file_object:
                        file_object.write("")

                    writer.Write()

                    with open(
                        update_release.UpdateReleaseScriptWriter.PATH,
                        "r",
                        encoding="utf-8",
                    ) as file_object:
                        file_content = file_object.read()
                finally:
                    os.chdir(current_working_directory)

            self.assertIn(f"-i {expected_module:s}/__init__.py\n", file_content)
            self.assertIn(
                f"find {expected_module:s} docs tests utils run_tests.py "
                "-name '*.py'",
                file_content,
            )
            self.assertIn(
                f"{project_name:s} (${{VERSION}}-1) unstable; urgency=low\n",
                file_content,
            )
            self.assertIn("tox -edocs\n", file_content)


if __name__ == "__main__":
    unittest.main()
