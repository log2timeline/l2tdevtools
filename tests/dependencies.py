#!/usr/bin/env python3
"""Tests for the helper to check for dependencies."""

import configparser
import io
import os
import unittest

from l2tdevtools import dependencies

from tests import test_lib


class DependencyDefinitionTest(test_lib.BaseTestCase):
    """Tests for the dependency definition."""

    def testInitialize(self):
        """Tests the __init__ function."""
        dependency_definition = dependencies.DependencyDefinition("test")
        self.assertIsNotNone(dependency_definition)


class DependencyDefinitionReaderTest(test_lib.BaseTestCase):
    """Tests for the dependency definition reader."""

    # pylint: disable=protected-access

    _TEST_CONFIGURATION_DATA = "\n".join(
        [
            "[dfdatetime]",
            "dpkg_name: python3-dfdatetime",
            "minimum_version: 20160814",
            "rpm_name: python3-dfdatetime",
            "version_property: __version__",
        ]
    )

    def testGetConfigValue(self):
        """Tests the _GetConfigValue function."""
        test_reader = dependencies.DependencyDefinitionReader()

        file_object = io.StringIO(self._TEST_CONFIGURATION_DATA)
        config_parser = configparser.ConfigParser(interpolation=None)
        config_parser.read_file(file_object)

        configuration_value = test_reader._GetConfigValue(
            config_parser, "dfdatetime", "dpkg_name"
        )
        self.assertEqual(configuration_value, "python3-dfdatetime")

        with self.assertRaises(configparser.NoSectionError):
            test_reader._GetConfigValue(config_parser, "bogus", "dpkg_name")

        configuration_value = test_reader._GetConfigValue(
            config_parser, "dfdatetime", "bogus"
        )
        self.assertIsNone(configuration_value)

    def testRead(self):
        """Tests the Read function."""
        test_reader = dependencies.DependencyDefinitionReader()

        file_object = io.StringIO(self._TEST_CONFIGURATION_DATA)
        definitions = list(test_reader.Read(file_object))

        self.assertEqual(len(definitions), 1)


class DependencyHelperTest(test_lib.BaseTestCase):
    """Tests for the dependency helper."""

    # pylint: disable=protected-access

    def testInitialize(self):
        """Tests the __init__ function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )
        self.assertIsNotNone(dependency_helper)

        dependencies_file = self._GetTestFilePath(["bogus.ini"])
        with self.assertRaises(IOError):
            dependencies.DependencyHelper(dependencies_file=dependencies_file)

    def testCheckPythonModule(self):
        """Tests the _CheckPythonModule function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        dependency = dependencies.DependencyDefinition("os")
        result, _ = dependency_helper._CheckPythonModule(dependency)
        self.assertTrue(result)

        dependency = dependencies.DependencyDefinition("bogus")
        result, _ = dependency_helper._CheckPythonModule(dependency)
        self.assertFalse(result)

    def testCheckPythonModuleVersion(self):
        """Tests the _CheckPythonModuleVersion function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        module_object = dependency_helper._ImportPythonModule("os")

        result, _ = dependency_helper._CheckPythonModuleVersion(
            "os", module_object, "__version__", "1.0", "2.0"
        )
        self.assertFalse(result)

        # TODO: add test with version with suffix 17.0.0b1

    def testImportPythonModule(self):
        """Tests the _ImportPythonModule function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        module_object = dependency_helper._ImportPythonModule("os")
        self.assertIsNotNone(module_object)

        # TODO: add test with submodule.

    # TODO: add tests for _PrintCheckDependencyStatus

    def testCheckDependencies(self):
        """Tests the CheckDependencies function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        dependency_helper.CheckDependencies(verbose_output=False)

    def testCheckTestDependencies(self):
        """Tests the CheckTestDependencies function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        dependency_helper.CheckTestDependencies(verbose_output=False)

    def testGetDPKGDepends(self):
        """Tests the GetDPKGDepends function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        dpkg_depends = dependency_helper.GetDPKGDepends()
        self.assertEqual(len(dpkg_depends), 1)

    def testGetDPKGRecommends(self):
        """Tests the GetDPKGRecommends function."""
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
                    "dpkg_name: python3-yaml\n"
                    "minimum_version: 3.10\n"
                    "pypi_name: PyYAML\n"
                )

            dependency_helper = dependencies.DependencyHelper(
                dependencies_file=dependencies_file
            )

        self.assertEqual(
            dependency_helper.GetDPKGDepends(exclude_optional=True),
            ["python3-yaml (>= 3.10)"],
        )
        self.assertEqual(
            dependency_helper.GetDPKGDepends(),
            [
                "python3-keramics (>= 0.0.1)",
                "python3-xattr (>= 0.7.2)",
                "python3-yaml (>= 3.10)",
            ],
        )
        self.assertEqual(
            dependency_helper.GetDPKGRecommends(),
            [
                "python3-keramics (>= 0.0.1)",
                "python3-xattr (>= 0.7.2)",
            ],
        )
        self.assertEqual(
            dependency_helper.GetDPKGRecommends(exclude_version=True),
            ["python3-keramics", "python3-xattr"],
        )

    def testGetL2TBinaries(self):
        """Tests the GetL2TBinaries function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        l2tbinaries = dependency_helper.GetL2TBinaries()
        self.assertEqual(len(l2tbinaries), 1)

    def testGetInstallRequires(self):
        """Tests the GetInstallRequires function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        install_requires = dependency_helper.GetInstallRequires()
        self.assertEqual(len(install_requires), 1)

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
                    "[pytest]\n"
                    "minimum_version: 7.0.0\n"
                )

            dependency_helper = dependencies.DependencyHelper(
                dependencies_file=dependencies_file,
                test_dependencies_file=test_dependencies_file,
            )

        install_requires = dependency_helper.GetInstallRequires(test_dependencies=True)
        self.assertEqual(install_requires, ["fakeredis >= 1.4.1", "pytest >= 7.0.0"])

        install_requires = dependency_helper.GetInstallRequires(
            exclude_optional=True, test_dependencies=True
        )
        self.assertEqual(install_requires, ["pytest >= 7.0.0"])

    def testGetOptionalInstallRequires(self):
        """Tests the GetOptionalInstallRequires function."""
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

        self.assertEqual(
            dependency_helper.GetInstallRequires(exclude_optional=True),
            ["PyYAML >= 3.10"],
        )
        self.assertEqual(
            dependency_helper.GetOptionalInstallRequires(),
            {
                "keramics": "pykeramics >= 0.0.1",
                "xattr": 'xattr >= 0.7.2 ; platform_system != \\"Windows\\"',
            },
        )

    def testGetPylintRcExtensionPkgs(self):
        """Tests the GetPylintRcExtensionPkgs function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        extension_packages = dependency_helper.GetPylintRcExtensionPkgs()
        self.assertEqual(len(extension_packages), 0)

    def testGetRPMRequires(self):
        """Tests the GetRPMRequires function."""
        dependencies_file = self._GetTestFilePath(["dependencies.ini"])
        self._SkipIfPathNotExists(dependencies_file)

        dependency_helper = dependencies.DependencyHelper(
            dependencies_file=dependencies_file
        )

        rpm_requires = dependency_helper.GetRPMRequires()
        self.assertEqual(len(rpm_requires), 1)


if __name__ == "__main__":
    unittest.main()
