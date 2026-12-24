"""Writer for utils/update_release.sh files."""

import os

from l2tdevtools.dependency_writers import interface


class UpdateReleaseScriptWriter(interface.DependencyFileWriter):
    """Update release script file writer."""

    _TEMPLATE_FILE = os.path.join("data", "templates", "update_release.sh")

    PATH = os.path.join("utils", "update_release.sh")

    def Write(self):
        """Writes a utils/update_release.sh file."""
        python_module_name = self._project_definition.name

        if self._project_definition.name.endswith("-kb"):
            python_module_name = "".join([python_module_name[:-3], "rc"])

        template_mappings = {"python_module_name": python_module_name}

        template_file = os.path.join(self._l2tdevtools_path, self._TEMPLATE_FILE)
        file_content = [self._GenerateFromTemplate(template_file, template_mappings)]

        paths_to_update = []
        for path in (python_module_name, "docs", "scripts", "tests", "tools", "utils"):
            if os.path.isdir(path):
                paths_to_update.append(path)

        if os.path.isfile("run_tests.py"):
            paths_to_update.append("run_tests.py")

        if paths_to_update:
            paths = " ".join(paths_to_update)
            file_content.append(
                "\n# Ensure shebangs of Python scripts are consistent.\n"
                f"find {paths:s} -name '*.py' -exec "
                "sed '1s?^#!.*$?#!/usr/bin/env python3?' -i {} \\;\n"
            )

        if self._project_definition.name == "plaso":
            file_content.append(
                "\n"
                "find plaso/scripts -name '*.py' -exec "
                "grep -H -L '#!/usr/bin/env python3' {} \\; | "
                "grep -v -e '__init__.py'\n"
                "find tests -name '*.py' -exec "
                "grep -H -L '#!/usr/bin/env python3' {} \\; | "
                "grep -v -e '__init__.py' -e 'test_lib.py'\n"
            )

        if os.path.isdir(os.path.join("config", "dpkg")):
            maintainer = self._project_definition.maintainer or ""
            file_content.append(
                "\n"
                "# Update the version in the dpkg configuration files.\n"
                "DPKG_DATE=$(date -R)\n"
                "\n"
                "cat > config/dpkg/changelog << EOT\n"
                f"{self._project_definition.name:s} (${{VERSION}}-1) "
                "unstable; urgency=low\n"
                "\n"
                "  * Auto-generated\n"
                "\n"
                f" -- {maintainer:s}  ${{DPKG_DATE}}\n"
                "EOT\n"
            )

        if os.path.isfile(os.path.join("utils", "export_date_time_values.py")):
            file_content.append(
                "\n"
                "# Regenerate the supported date and time values documentation.\n"
                "PYTHONPATH=. ./utils/export_date_time_values.py > "
                "docs/sources/Supported-date-and-time-values.md\n"
            )

        if self._project_definition.name == "plaso":
            file_content.append(
                "\n"
                "# Regenerate the parser and plugins documentation.\n"
                "PYTHONPATH=. ./plaso/scripts/log2timeline.py --parsers list "
                "--use-markdown > docs/sources/user/Parsers-and-plugins.md\n"
                "\n"
                "# Regenerate the output modules documentation.\n"
                "# PYTHONPATH=. ./plaso/scripts/psort.py --output-format list "
                "--use-markdown > docs/sources/user/Output-and-formatting.md\n"
                "\n"
                "# Regenerate the supported formats documentation.\n"
                "# TODO: generate supported formats.\n"
                "# PYTHONPATH=. ./utils/export_supported_formats.py > "
                "docs/sources/Supported-formats.md\n"
            )
        elif self._project_definition.name == "dfvfs":
            file_content.append(
                "\n"
                "# Regenerate the supported formats documentation.\n"
                "# TODO: generate supported formats.\n"
                "# PYTHONPATH=. ./utils/export_supported_formats.py > "
                "docs/sources/Supported-formats.md\n"
            )

        if os.path.isdir("docs"):
            file_content.append("\n# Regenerate the API documentation.\ntox -edocs\n")

        if os.path.isfile(
            os.path.join("utils", "check_unused_formatter_definitions.sh")
        ):
            file_content.append(
                "\n"
                "# Check for unused entries in plaso/data/formatters/*.yaml\n"
                "./utils/check_unused_formatter_definitions.sh\n"
            )

        if os.path.isfile(os.path.join("utils", "check_unused_timeliner_entries.sh")):
            file_content.append(
                "\n"
                "# Check for unused entries in plaso/data/timeliner.yaml\n"
                "./utils/check_unused_timeliner_entries.sh\n"
            )

        with open(self.PATH, "w", encoding="utf-8") as file_object:
            file_object.write("".join(file_content))
