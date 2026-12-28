"""Writer for tox.ini files."""

import glob
import os

from l2tdevtools.dependency_writers import interface


class ToxIniWriter(interface.DependencyFileWriter):
    """Tox.ini file writer."""

    _TEMPLATE_DIRECTORY = os.path.join("data", "templates", "tox.ini")

    PATH = "tox.ini"

    def _GenerateFromTemplate(self, template_filename, template_mappings):
        """Generates file context based on a template file.

        Args:
          template_filename (str): path of the template file.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.

        Returns:
          str: output based on the template string.

        Raises:
          RuntimeError: if the template cannot be formatted.
        """
        template_filename = os.path.join(
            self._l2tdevtools_path, self._TEMPLATE_DIRECTORY, template_filename
        )
        return super()._GenerateFromTemplate(template_filename, template_mappings)

    def Write(self):
        """Writes a tox.ini file."""
        python_dependencies = self._GetPyPIPythonDependencies()
        # Optional test dependencies are not installed, the tests that require
        # them are skipped.
        test_dependencies = self._GetPyPITestDependencies(
            python_dependencies, exclude_optional=True
        )

        python_module_name = self._project_definition.name

        if self._project_definition.name.endswith("-kb"):
            python_module_name = "".join([python_module_name[:-3], "rc"])

        paths_to_lint_python = []
        paths_to_lint_yaml = []

        if os.path.isdir(python_module_name):
            paths_to_lint_python.append(python_module_name)

            yaml_glob = os.path.join(python_module_name, "**", "*.yaml")
            if glob.glob(yaml_glob, recursive=True):
                paths_to_lint_yaml.append(python_module_name)

        if os.path.isdir("benchmarks"):
            paths_to_lint_python.append("benchmarks")

        if os.path.isdir("data"):
            yaml_glob = os.path.join("data", "**", "*.yaml")
            if glob.glob(yaml_glob, recursive=True):
                paths_to_lint_yaml.append("data")

        if os.path.isdir("scripts"):
            paths_to_lint_python.append("scripts")

        if os.path.isdir("test_data"):
            yaml_glob = os.path.join("test_data", "**", "*.yaml")
            if glob.glob(yaml_glob, recursive=True):
                paths_to_lint_yaml.append("test_data")

        if os.path.isdir("tests"):
            paths_to_lint_python.append("tests")

            yaml_glob = os.path.join("tests", "**", "*.yaml")
            if glob.glob(yaml_glob, recursive=True):
                paths_to_lint_yaml.append("tests")

        if os.path.isdir("tools"):
            paths_to_lint_python.append("tools")

        envlist = ["py3{10,11,12,13,14,15}", "black", "coverage", "docformatter"]
        if os.path.isdir("docs"):
            envlist.append("docs")

        envlist.extend(["pylint", "wheel"])

        if paths_to_lint_yaml and self._project_definition.name != "l2tdevtools":
            envlist.append("yamllint")

        optional_dependencies = self._GetPyPIOptionalDependencies()
        if optional_dependencies:
            extras_all = "extras = all\n"
            extras_empty = "extras =\n"
        else:
            extras_all = ""
            extras_empty = ""

        run_tests_options = ""
        if os.path.isfile("run_tests.py"):
            with open("run_tests.py", "r", encoding="utf-8") as file_object:
                if "--fail-unless-has-test-file" in file_object.read():
                    run_tests_options = " --fail-unless-has-test-file"

        formatted_test_dependencies = []
        for test_dependency in test_dependencies:
            formatted_test_dependencies.append(f"  coverage: {test_dependency:s}\n")
            formatted_test_dependencies.append(
                f"  py3{{10,11,12,13,14,15}}: {test_dependency:s}\n"
            )

        benchmark_dependencies = [
            f"  {test_dependency:s}\n" for test_dependency in test_dependencies
        ]
        benchmark_dependencies.append("  pytest-benchmark\n")

        template_mappings = {
            "benchmark_dependencies": "".join(benchmark_dependencies),
            "envlist": ",".join(envlist),
            "extras_all": extras_all,
            "extras_empty": extras_empty,
            "paths_to_lint_python": " ".join(sorted(paths_to_lint_python)),
            "paths_to_lint_yaml": " ".join(sorted(paths_to_lint_yaml)),
            "project_name": self._project_definition.name,
            "python_module_name": python_module_name,
            "run_tests_options": run_tests_options,
            "test_dependencies": "".join(formatted_test_dependencies),
        }
        file_content = []

        template_data = self._GenerateFromTemplate("header", template_mappings)
        file_content.append(template_data)

        if os.path.isdir("benchmarks"):
            template_data = self._GenerateFromTemplate(
                "testenv_benchmark", template_mappings
            )
            file_content.append(template_data)

        template_data = self._GenerateFromTemplate("testenv_black", template_mappings)
        file_content.append(template_data)

        template_data = self._GenerateFromTemplate(
            "testenv_docformatter", template_mappings
        )
        file_content.append(template_data)

        if os.path.isdir("docs"):
            template_data = self._GenerateFromTemplate(
                "testenv_docs", template_mappings
            )
            file_content.append(template_data)

        template_data = self._GenerateFromTemplate("testenv_pylint", template_mappings)
        file_content.append(template_data)

        if paths_to_lint_yaml and self._project_definition.name != "l2tdevtools":
            template_data = self._GenerateFromTemplate(
                "testenv_yamllint", template_mappings
            )
            file_content.append(template_data)

        file_content = "".join(file_content)

        with open(self.PATH, "w", encoding="utf-8") as file_object:
            file_object.write(file_content)
