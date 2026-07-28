class ProcessEngine:

    def __init__(self, repository):

        self.repository = repository

        self.steps = []

    def initialize(self):

        self.steps = self.repository.load()

        print()
        print("Production Process")
        print()

        for step in self.steps:

            print(
                f"{step.sequence:2d}  "
                f"{step.name:<20}"
                f"{step.source_department}"
                f" -> "
                f"{step.destination_department}"
            )

        return self.steps
