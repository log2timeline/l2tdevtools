"""Writer for .gitignore files."""

import os

from l2tdevtools.dependency_writers import interface


class GitIgnoreWriter(interface.DependencyFileWriter):
    """Gitignore file writer."""

    _TEMPLATE_FILE = os.path.join("data", "templates", "gitignore")

    PATH = ".gitignore"

    def Write(self):
        """Writes a .gitignore file."""
        python_module_name = self._project_definition.name

        if self._project_definition.name.endswith("-kb"):
            python_module_name = "".join([python_module_name[:-3], "rc"])

        template_mappings = {"python_module_name": python_module_name}

        template_file = os.path.join(self._l2tdevtools_path, self._TEMPLATE_FILE)
        file_content = self._GenerateFromTemplate(template_file, template_mappings)

        with open(self.PATH, "w", encoding="utf-8") as file_object:
            file_object.write(file_content)
