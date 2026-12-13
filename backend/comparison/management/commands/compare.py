"""python manage.py compare"""
from django.core.management.base import BaseCommand

from comparison import random_orders, scenarios
from comparison.experiments import measure_changes
from comparison.metrics import run_metrics


class Command(BaseCommand):
    help = "Equivalence of the two variants, code metrics and the change experiment."

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING(
            "1) Equivalence: 4 fixed orders"))
        ok = scenarios.ruleaza()
        self.stdout.write("")
        self.stdout.write(self.style.MIGRATE_HEADING(
            "2) Equivalence: 200 000 random orders"))
        ok = random_orders.ruleaza()["different"] == 0 and ok
        self.stdout.write("")
        self.stdout.write(self.style.MIGRATE_HEADING("3) Code metrics (radon)"))
        run_metrics.ruleaza()
        self.stdout.write("")
        self.stdout.write(self.style.MIGRATE_HEADING("4) Change experiment (git diff)"))
        measure_changes.run()
        self.stdout.write("")
        self.stdout.write("Speed: python manage.py benchmark (takes a few minutes)")
        if ok:
            self.stdout.write(self.style.SUCCESS("\nDone: the variants are equivalent, results saved in comparison/results/."))
        else:
            self.stdout.write(self.style.ERROR("\nThe variants are NOT equivalent, check the implementation."))
