from models.leave_request import LeaveRequest


class LeaveService:
    def __init__(
        self, employee_repository, leave_repository, balance_repository,
        validation_service, notification_service
    ):
        self.employee_repository = employee_repository
        self.leave_repository = leave_repository
        self.balance_repository = balance_repository
        self.validation_service = validation_service
        self.notification_service = notification_service

    def apply_leave(self, employee_id, leave_type, start_date, end_date):
        employee = self.employee_repository.find_by_id(employee_id)
        if employee is None:
            raise ValueError("Employee not found.")

        days = self.validation_service.calculate_working_days(start_date, end_date)
        self.validation_service.validate_balance(employee_id, leave_type, days)
        self.validation_service.validate_no_overlap(employee_id, start_date, end_date)

        request = LeaveRequest(
            employee_id=employee_id,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            total_days=days,
        )
        self.leave_repository.save(request)

        manager = (
            self.employee_repository.find_by_id(employee.manager_id)
            if employee.manager_id else None
        )
        if manager:
            self.notification_service.notify_manager(manager, request)
        return request

    def cancel_leave(self, request_id, employee_id):
        request = self.leave_repository.find_by_id(request_id)
        if request is None:
            raise ValueError("Leave request not found.")
        if request.employee_id != employee_id:
            raise PermissionError("Cannot cancel another employee's request.")
        request.cancel()
        self.leave_repository.update(request)
        employee = self.employee_repository.find_by_id(employee_id)
        self.notification_service.notify_employee(employee, "Your leave request was cancelled.")
        return request

    def get_leave_history(self, employee_id):
        return self.leave_repository.find_by_employee(employee_id)
