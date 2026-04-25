"""Specialist agent implementations."""

from src.agents.base import BaseAgent


class GeneralCounselAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("general_counsel", "General Counsel")


class CorporateAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("corporate", "Corporate")


class IPAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("ip", "IP Specialist")


class ComplianceAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("compliance", "Compliance")
