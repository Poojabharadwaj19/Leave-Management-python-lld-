import unittest
from datetime import date

from enums.leave_type import LeaveType
from enums.leave_status import LeaveStatus
from models.employee import Employee
from models.manager import Manager
from repositories.employee_repository import EmployeeRepository
from repositories.leave_repository import LeaveRepository
from repositories.leave_balance_repository import LeaveBalanceRepository
from services.leave_validation_service import LeaveValidationService
from services.notification_service import NotificationService
from services.leave_service import LeaveService
from services.approval_service import ApprovalService
from strategies.manager_approval_strategy import ManagerApprovalStrategy


class LeaveManagementTests(unittest.TestCase):
    def setUp(self):
        self.employees = EmployeeRepository()
        self.leaves = LeaveRepository()
        self.balances = LeaveBalanceRepository()
        self.notifications = NotificationService()
        self.manager = Manager("M1", "Manager", "manager@example.com")
        self.employee = Employee("E1", "Employee", "employee@example.com", "M1")
        self.employees.save(self.manager)
        self.employees.save(self.employee)
        self.balances.create_balance("E1", LeaveType.CASUAL, 10)
        validator = LeaveValidationService(self.leaves, self.balances)
        self.leave_service = LeaveService(
            self.employees, self.leaves, self.balances,
            validator, self.notifications
        )
        self.approval_service = ApprovalService(
            self.employees, self.leaves, self.balances,
            ManagerApprovalStrategy(), self.notifications
        )

    def test_apply_and_approve_deducts_balance(self):
        request = self.leave_service.apply_leave(
            "E1", LeaveType.CASUAL, date(2027, 1, 4), date(2027, 1, 5)
        )
        self.assertEqual(request.status, LeaveStatus.PENDING)
        self.assertEqual(self.balances.get_balance("E1", LeaveType.CASUAL).used_days, 0)

        self.approval_service.approve_leave(request.request_id, "M1")
        self.assertEqual(request.status, LeaveStatus.APPROVED)
        self.assertEqual(self.balances.get_balance("E1", LeaveType.CASUAL).used_days, 2)

    def test_overlapping_request_is_rejected(self):
        self.leave_service.apply_leave(
            "E1", LeaveType.CASUAL, date(2027, 1, 4), date(2027, 1, 5)
        )
        with self.assertRaises(ValueError):
            self.leave_service.apply_leave(
                "E1", LeaveType.CASUAL, date(2027, 1, 5), date(2027, 1, 6)
            )

    def test_unauthorized_manager_cannot_approve(self):
        other_manager = Manager("M2", "Other", "other@example.com")
        self.employees.save(other_manager)
        request = self.leave_service.apply_leave(
            "E1", LeaveType.CASUAL, date(2027, 1, 4), date(2027, 1, 4)
        )
        with self.assertRaises(PermissionError):
            self.approval_service.approve_leave(request.request_id, "M2")

    def test_cancel_pending_request_does_not_deduct_balance(self):
        request = self.leave_service.apply_leave(
            "E1", LeaveType.CASUAL, date(2027, 1, 4), date(2027, 1, 4)
        )
        self.leave_service.cancel_leave(request.request_id, "E1")
        self.assertEqual(request.status, LeaveStatus.CANCELLED)
        self.assertEqual(self.balances.get_balance("E1", LeaveType.CASUAL).used_days, 0)


if __name__ == "__main__":
    unittest.main()
