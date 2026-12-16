from datetime import date

from enums.leave_type import LeaveType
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


def main():
    employees = EmployeeRepository()
    leave_repo = LeaveRepository()
    balance_repo = LeaveBalanceRepository()
    notifications = NotificationService()

    manager = Manager("M101", "Rahul", "rahul@company.com")
    employee = Employee("E101", "Pooja", "pooja@company.com", manager_id="M101")
    employees.save(manager)
    employees.save(employee)

    balance_repo.create_balance("E101", LeaveType.CASUAL, 12)
    balance_repo.create_balance("E101", LeaveType.SICK, 8)
    balance_repo.create_balance("E101", LeaveType.EARNED, 15)

    validator = LeaveValidationService(leave_repo, balance_repo)
    leave_service = LeaveService(
        employees, leave_repo, balance_repo, validator, notifications
    )
    approval_service = ApprovalService(
        employees, leave_repo, balance_repo,
        ManagerApprovalStrategy(), notifications
    )

    request = leave_service.apply_leave(
        "E101", LeaveType.CASUAL, date(2027, 1, 4), date(2027, 1, 5)
    )
    print(f"Created request: {request.request_id} ({request.status.value})")

    approval_service.approve_leave(request.request_id, "M101")
    print(f"Updated status: {leave_repo.find_by_id(request.request_id).status.value}")
    print("Remaining casual leave:", balance_repo.get_balance(
        "E101", LeaveType.CASUAL
    ).available_days())


if __name__ == "__main__":
    main()
