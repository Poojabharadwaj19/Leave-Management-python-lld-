from dataclasses import dataclass
from enums.leave_type import LeaveType


@dataclass
class LeaveBalance:
    employee_id: str
    leave_type: LeaveType
    allocated_days: int
    used_days: int = 0

    def __post_init__(self):
        if self.allocated_days < 0 or self.used_days < 0:
            raise ValueError("Leave days cannot be negative.")
        if self.used_days > self.allocated_days:
            raise ValueError("Used leave cannot exceed allocated leave.")

    def available_days(self) -> int:
        return self.allocated_days - self.used_days

    def deduct(self, days: int):
        if days <= 0:
            raise ValueError("Days to deduct must be positive.")
        if days > self.available_days():
            raise ValueError("Insufficient leave balance.")
        self.used_days += days

    def credit(self, days: int):
        if days <= 0:
            raise ValueError("Days to credit must be positive.")
        if days > self.used_days:
            raise ValueError("Cannot credit more days than have been used.")
        self.used_days -= days
