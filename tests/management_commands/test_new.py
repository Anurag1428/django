import shutil
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import CommandError, call_command
from django.test import SimpleTestCase


class NewCommandTests(SimpleTestCase):
    def run_new(self, name="newproj", **kwargs):
        temp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp_dir, True)
        call_command("new", name, directory=temp_dir, stdout=StringIO(), **kwargs)
        return Path(temp_dir)

    def test_default_template_creates_a_project_with_the_app_inside_it(self):
        folder = self.run_new(interactive=False)

        self.assertTrue((folder / "manage.py").is_file())
        package = folder / "newproj"
        for name in ("admin.py", "apps.py", "models.py", "tests.py", "views.py"):
            self.assertTrue((package / name).is_file(), name)
        self.assertTrue((package / "migrations" / "__init__.py").is_file())
        self.assertIn("    'newproj',", (package / "settings.py").read_text())
        self.assertIn(
            "class NewprojConfig(AppConfig):", (package / "apps.py").read_text()
        )

    def test_the_classic_template_is_still_available(self):
        folder = self.run_new(template_choice="2", interactive=False)

        package = folder / "newproj"
        self.assertTrue((package / "settings.py").is_file())
        self.assertFalse((package / "models.py").exists())
        self.assertNotIn("    'newproj',", (package / "settings.py").read_text())

    def test_noinput_does_not_ask_for_a_choice(self):
        temp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp_dir, True)
        out = StringIO()

        call_command("new", "newproj", directory=temp_dir, stdout=out, interactive=False)

        self.assertNotIn("What type of project", out.getvalue())

    def test_an_unknown_choice_is_rejected(self):
        with self.assertRaises(CommandError):
            call_command("new", "newproj", template_choice="9", interactive=False)
