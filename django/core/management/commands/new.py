import os

import django
from django.core.management.base import CommandError
from django.core.management.templates import TemplateCommand

TEMPLATES = {
    "1": ("A standard project", "project_app_template"),
    "2": ("A classic project", "project_template"),
}


class Command(TemplateCommand):
    help = (
        "Creates a new Django project from one of the built-in templates. The "
        "default template puts the app inside the project package."
    )
    missing_args_message = "You must provide a project name."
    requires_settings = False

    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            "--template-choice",
            choices=sorted(TEMPLATES),
            help="Use this built-in template instead of asking for one.",
        )
        parser.add_argument(
            "--noinput",
            "--no-input",
            action="store_false",
            dest="interactive",
            default=True,
            help="Do not prompt for the template, use the default one.",
        )

    def handle(self, **options):
        project_name = options.pop("name")
        target = options.pop("directory")
        choice = options.pop("template_choice", None)
        if choice is None:
            if options.get("interactive", True):
                self.stdout.write("What type of project do you want to create?")
                for key in sorted(TEMPLATES):
                    label, _ = TEMPLATES[key]
                    self.stdout.write("  %s. %s" % (key, label))
                choice = input("Select an option [1]: ").strip() or "1"
            else:
                choice = "1"
        if choice not in TEMPLATES:
            raise CommandError("%r is not one of the built-in templates." % choice)
        if not options.get("template"):
            directory = TEMPLATES[choice][1]
            options["template"] = os.path.join(django.__path__[0], "conf", directory)
        return super().handle("project", project_name, target, **options)
