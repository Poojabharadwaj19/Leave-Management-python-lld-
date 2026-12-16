from strategies.leave_approval_strategy import LeaveApprovalStrategy


class ManagerApprovalStrategy(LeaveApprovalStrategy):
    def authorize(self, manager, employee):
        if employee.manager_id != manager.employee_id:
            raise PermissionError("Manager is not authorized for this employee.")
