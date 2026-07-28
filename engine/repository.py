"""
=========================================================
Module  : Repository Engine
File    : repository.py
Version : 0.0.4
Status  : Development
=========================================================
"""

import json
from pathlib import Path
from models.building import Building
from models.department import Department
from models.utility import Utility
from models.road import Road
from models.logistics import Logistics
from models.parking import Parking
from models.project import Project
from models.plot import Plot


class Repository:

    def __init__(self):

        self.project = None

        self.plot = None

        self.buildings = []

        self.departments = []

        self.machines = []
        
        self.utilities = []
        
        self.roads = []
        
        self.parking = []

        self.logistics = []

    def load_project(self):

        file = Path("repository") / "project.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

            self.project = Project(**data)

    def get_project(self):

        return self.project

    def load_plot(self):

        file = Path("repository") / "plot.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.plot = Plot(**data)

    def get_plot(self):

        return self.plot

    def load_buildings(self):

        file = Path("repository") / "buildings.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.buildings = [Building(**item) for item in data]

    def get_buildings(self):

        return self.buildings

    def load_departments(self):

        file = Path("repository") / "departments.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.departments = [Department(**item) for item in data]

    def get_departments(self):

        return self.departments

    def load_machines(self):

        from repository.machines import load_machines

        self.machines = load_machines(
            "repository/data/machines.json"
        )

    def get_machines(self):

        return self.machines

    def load_utilities(self):

        file = Path("repository") / "utilities.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.utilities = [Utility(**item) for item in data]

    def get_utilities(self):

        return self.utilities

    def load_roads(self):

        file = Path("repository") / "roads.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.roads = [Road(**item) for item in data]

    def get_roads(self):

        return self.roads

    def load_parking(self):

        file = Path("repository") / "parking.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.parking = [Parking(**item) for item in data]

    def get_parking(self):

        return self.parking

    def load_logistics(self):

        file = Path("repository") / "logistics.json"

        if not file.exists():

            raise FileNotFoundError(
                f"Repository file not found : {file}"
            )

        with open(file, "r", encoding="utf-8") as fp:

            data = json.load(fp)

        self.logistics = [Logistics(**item) for item in data]

    def get_logistics(self):

        return self.logistics
