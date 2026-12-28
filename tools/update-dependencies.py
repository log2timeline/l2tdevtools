#!/usr/bin/env python3
# pylint: disable=invalid-name
"""Script to update the dependencies in various configuration files."""

import os
import shutil
import sys

from l2tdevtools import dependencies
from l2tdevtools.helpers import project

from l2tdevtools.dependency_writers import check_dependencies
from l2tdevtools.dependency_writers import dependencies_py
from l2tdevtools.dependency_writers import dpkg
from l2tdevtools.dependency_writers import gift_copr
from l2tdevtools.dependency_writers import gift_ppa
from l2tdevtools.dependency_writers import gitignore
from l2tdevtools.dependency_writers import github_actions
from l2tdevtools.dependency_writers import jenkins_scripts
from l2tdevtools.dependency_writers import linux_scripts
from l2tdevtools.dependency_writers import pylint_rc
from l2tdevtools.dependency_writers import pyproject
from l2tdevtools.dependency_writers import sphinx_docs
from l2tdevtools.dependency_writers import tox_ini
from l2tdevtools.dependency_writers import update_release


def Main():
    """Entry point of console script.

    Returns:
      int: exit code that is provided to sys.exit().
    """
    l2tdevtools_path = os.path.abspath(__file__)
    l2tdevtools_path = os.path.dirname(l2tdevtools_path)
    l2tdevtools_path = os.path.dirname(l2tdevtools_path)

    project_path = os.getcwd()
    projects_helper = project.ProjectHelper(project_path)
    project_definition = projects_helper.ReadDefinitionFile()

    dependencies_helper = dependencies.DependencyHelper()

    for writer_class in (
        gitignore.GitIgnoreWriter,
        pylint_rc.PylintRcWriter,
        pyproject.PyprojectTomlWriter,
    ):
        writer = writer_class(l2tdevtools_path, project_definition, dependencies_helper)
        writer.Write()

    for writer_class in (
        github_actions.GitHubActionsBuildWheelYmlWriter,
        github_actions.GitHubActionsLintYmlWriter,
        github_actions.GitHubActionsTestDockerYmlWriter,
        github_actions.GitHubActionsTestDocsYmlWriter,
        github_actions.GitHubActionsTestMacOSYmlWriter,
        github_actions.GitHubActionsTestToxYmlWriter,
        github_actions.GitHubActionsTestWindowsYmlWriter,
        check_dependencies.CheckDependenciesWriter,
        dependencies_py.DependenciesPyWriter,
        dpkg.DPKGCompatWriter,
        dpkg.DPKGControlWriter,
        dpkg.DPKGRulesWriter,
        gift_copr.GIFTCOPRInstallScriptWriter,
        gift_ppa.GIFTPPAInstallScriptWriter,
        jenkins_scripts.LinuxRunEndToEndTestsScriptWriter,
        jenkins_scripts.RunPython3EndToEndTestsScriptWriter,
        linux_scripts.UbuntuInstallationScriptWriter,
        sphinx_docs.ReadthedocsConfigurationWriter,
        sphinx_docs.SphinxBuildConfigurationWriter,
        sphinx_docs.SphinxBuildRequirementsWriter,
        tox_ini.ToxIniWriter,
        update_release.UpdateReleaseScriptWriter,
    ):
        if not os.path.exists(writer_class.PATH):
            continue

        writer = writer_class(l2tdevtools_path, project_definition, dependencies_helper)
        writer.Write()

    output_path = os.path.join("utils", "dependencies.py")
    if os.path.exists(output_path):
        input_path = os.path.join(l2tdevtools_path, "l2tdevtools", "dependencies.py")
        file_data = []
        with open(input_path, encoding="utf-8") as file_object:
            for line in file_object.readlines():
                if "# The following functions should not be included in " in line:
                    break

                file_data.append(line)

        file_data.pop()
        file_data = "".join(file_data)

        with open(output_path, "w", encoding="utf-8") as file_object:
            file_object.write(file_data)

    # Remove old configurations and scripts.
    script_path = os.path.join("config", "linux", "gift_ppa_install.sh")
    if os.path.isfile(script_path):
        os.remove(script_path)

    script_path = os.path.join("config", "macos")
    if os.path.isfile(script_path):
        shutil.rmtree(script_path)

    script_path = os.path.join(".travis.yml")
    if os.path.isfile(script_path):
        os.remove(script_path)

    script_path = os.path.join("config", "travis")
    if os.path.isfile(script_path):
        shutil.rmtree(script_path)

    return 0


if __name__ == "__main__":
    sys.exit(Main())
