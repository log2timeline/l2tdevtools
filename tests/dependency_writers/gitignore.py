#!/usr/bin/env python3
"""Tests for the .gitignore writer."""

import os
import unittest

from l2tdevtools import dependencies
from l2tdevtools import project_config
from l2tdevtools.dependency_writers import gitignore
from tests import test_lib


class GitIgnoreWriterTest(test_lib.BaseTestCase):
    """Tests the .gitignore writer."""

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

        writer = gitignore.GitIgnoreWriter(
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
            ("l2tdevtools", "l2tdevtools"),
            ("winreg-kb", "winregrc"),
        ):
            project_definition = project_config.ProjectDefinition()
            project_definition.name = project_name

            writer = gitignore.GitIgnoreWriter(
                l2tdevtools_path, project_definition, dependency_helper
            )

            with test_lib.TempDirectory() as temp_directory:
                current_working_directory = os.getcwd()
                try:
                    os.chdir(temp_directory)
                    writer.Write()

                    with open(
                        gitignore.GitIgnoreWriter.PATH, "r", encoding="utf-8"
                    ) as file_object:
                        file_content = file_object.read()
                finally:
                    os.chdir(current_working_directory)

            self.assertIn(f"/{expected_module:s}.egg-info\n", file_content)
            self.assertIn("coverage.xml\n", file_content)


if __name__ == "__main__":
    unittest.main()
