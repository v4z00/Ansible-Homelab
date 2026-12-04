import unittest
from pathlib import Path

import yaml
from jinja2 import StrictUndefined
from jinja2.nativetypes import NativeEnvironment


class Powerlevel10kEnvironmentTest(unittest.TestCase):
    def test_certificate_validation_controls_git_environment(self):
        role_tasks = Path(__file__).resolve().parents[2] / "roles/zsh/tasks/main.yml"
        tasks = yaml.safe_load(role_tasks.read_text(encoding="utf-8"))
        theme = next(task for task in tasks if task["name"] == "Powerlevel10k bereitstellen")
        clone = next(task for task in theme["block"] if "ansible.builtin.git" in task)
        jinja = NativeEnvironment(undefined=StrictUndefined)
        validate_template = jinja.from_string(theme["vars"]["zsh_theme_validate_certs"])
        environment_template = jinja.from_string(clone["environment"])

        cases = [
            ({}, True),
            ({"tls_validate_certs_default": True}, True),
            ({"tls_validate_certs_default": False}, False),
            ({"tls_validate_certs": {"zsh_installer_download": False}}, True),
            ({"tls_validate_certs": {"zsh_theme_clone": True}, "tls_validate_certs_default": False}, True),
            ({"tls_validate_certs": {"zsh_theme_clone": False}, "tls_validate_certs_default": True}, False),
        ]
        for variables, validate in cases:
            with self.subTest(variables=variables):
                rendered_validate = validate_template.render(**variables)
                self.assertIs(rendered_validate, validate)
                environment = environment_template.render(zsh_theme_validate_certs=rendered_validate)
                self.assertEqual(environment, {} if validate else {"GIT_SSL_NO_VERIFY": "1"})


if __name__ == "__main__":
    unittest.main()
