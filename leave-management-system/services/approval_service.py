class ApprovalService:
    def __init__(
        self, employee_repository, leave_repository, balance_repository,
        approval_strategy, notification_service
    ):
        self.employee_repository = employee_repository
        self.leave_repository = leave_repository
        self.balance_repository = balance_repository
        self.approval_strategy = approval_strategy
        self.notification_service = notification_service

    def _get_authorized_context(self, request_id, manager_id):
        request = self.leave_repository.find_by_id(request_id)
        if request is None:
            raise ValueError("Leave request not found.")
        employee = self.employee_repository.find_by_id(request.employee_id)
        manager = self.employee_repository.find_by_id(manager_id)
        if manager is None or employee is None:
            raise ValueError("Manager or employee not found.")
        self.approval_strategy.authorize(manager, employee)
        return request, employee

    def approve_leave(self, request_id, manager_id):
        request, employee = self._get_authorized_context(request_id, manager_id)
        if request.status.value != "PENDING":
            raise ValueError("Only pending requests can be approved.")

        # Revalidate at decision time; a production DB implementation must
        # perform this check, balance deduction and status update atomically.
        balance = self.balance_repository.get_balance(
            request.employee_id, request.leave_type
        )
        balance.deduct(request.total_days)
        request.approve()
        self.balance_repository.update(balance)
        self.leave_repository.update(request)
        self.notification_service.notify_employee(
            employee, f"Your leave request {request.request_id} was approved."
        )
        return request

    def reject_leave(self, request_id, manager_id, reason=""):
        request, employee = self._get_authorized_context(request_id, manager_id)
        request.reject(reason)
        self.leave_repository.update(request)
        self.notification_service.notify_employee(
            employee, f"Your leave request {request.request_id} was rejected."
        )
        return request
