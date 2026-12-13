"""python manage.py benchmark [--no-db]"""
from django.core.management.base import BaseCommand

from comparison import benchmark


class Command(BaseCommand):
    help = "Times both variants (median and p95 over 30 runs) and saves comparison/results/benchmark.json."

    def add_arguments(self, parser):
        parser.add_argument("--no-db", action="store_true", help="skip the part with the database")

    def handle(self, *args, **options):
        benchmark.run(log=self.stdout.write, database=not options["no_db"])
