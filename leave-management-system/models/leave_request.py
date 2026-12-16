from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4

from enums.leave_status import LeaveStatus
from enums.leave_type import LeaveType


@dataclass
class LeaveRequest:
    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    total_days: int
    request_id: str = field(default_factory=lambda: str(uuid4()))
    status: LeaveStatus = LeaveStatus.PENDING
    decision_reason: str = ""

    def approve(self):
        self._ensure_pending()
        self.status = LeaveStatus.APPROVED

    def reject(self, reason: str = ""):
        self._ensure_pending()
        self.status = LeaveStatus.REJECTED
        self.decision_reason = reason

    def cancel(self):
        self._ensure_pending()
        self.status = LeaveStatus.CANCELLED

    def _ensure_pending(self):
        if self.status is not LeaveStatus.PENDING:
            raise ValueError("Only pending leave requests can change status.")
