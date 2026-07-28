"""
=========================================================
Module  : Project Model
File    : project.py
Version : 0.0.5
Status  : Development
=========================================================
"""

from pydantic import BaseModel, Field
from models.analysis.analysis_results import AnalysisResults


class Project(BaseModel):

    project_name: str

    short_name: str

    client: str

    consultant: str

    location: str

    revision: str

    model_config = {"arbitrary_types_allowed": True}

    analysis: AnalysisResults = Field(default_factory=AnalysisResults)
