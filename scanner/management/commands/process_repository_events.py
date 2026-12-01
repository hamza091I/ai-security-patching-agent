from django.core.management.base import BaseCommand

from scanner.services.repo_events import process_queued_events


class Command(BaseCommand):
    help = "Fetch queued repository webhook commits and create scan jobs."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=20)

    def handle(self, *args, **options):
        processed, failed = process_queued_events(options["limit"])
        self.stdout.write(f"Processed repository events: {processed}; failed: {failed}")
