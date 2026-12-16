from dataclasses import dataclass
from enums.leave_type import LeaveType


@dataclass(frozen=True)
class LeavePolicy:
    leave_type: LeaveType
    annual_allocation: int

    def __post_init__(self):
        if self.annual_allocation < 0:
            raise ValueError("Annual allocation cannot be negative.")
