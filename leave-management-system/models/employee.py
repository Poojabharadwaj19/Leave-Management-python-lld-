from dataclasses import dataclass
from typing import Optional


@dataclass
class Employee:
    employee_id: str
    name: str
    email: str
    manager_id: Optional[str] = None
