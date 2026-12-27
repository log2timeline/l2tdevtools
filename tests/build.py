#!/usr/bin/env python3
"""Tests for the build tool."""

import unittest

from tools import build

from tests import test_lib


class ProjectBuilderTest(test_lib.BaseTestCase):
    """Tests for the project builder class."""

    _PACKAGE_NAMES = ["dh-autoreconf", "flex", "quilt"]

    def testGetInstallCommand(self):
        """Tests the GetInstallCommand function."""
        project_builder = build.ProjectBuilder("dpkg", "l2tdevtools", "build")
        install_command = project_builder.GetInstallCommand(self._PACKAGE_NAMES)
        self.assertEqual(install_command, "sudo apt install dh-autoreconf flex quilt")

        install_command = project_builder.GetInstallCommand([])
        self.assertIsNone(install_command)

        project_builder = build.ProjectBuilder("dpkg-source", "l2tdevtools", "build")
        install_command = project_builder.GetInstallCommand(self._PACKAGE_NAMES)
        self.assertEqual(install_command, "sudo apt install dh-autoreconf flex quilt")

        project_builder = build.ProjectBuilder("rpm", "l2tdevtools", "build")
        install_command = project_builder.GetInstallCommand(self._PACKAGE_NAMES)
        self.assertEqual(install_command, "sudo dnf install dh-autoreconf flex quilt")

        project_builder = build.ProjectBuilder("srpm", "l2tdevtools", "build")
        install_command = project_builder.GetInstallCommand(self._PACKAGE_NAMES)
        self.assertEqual(install_command, "sudo dnf install dh-autoreconf flex quilt")

        project_builder = build.ProjectBuilder("wheel", "l2tdevtools", "build")
        install_command = project_builder.GetInstallCommand(self._PACKAGE_NAMES)
        self.assertIsNone(install_command)


if __name__ == "__main__":
    unittest.main()
