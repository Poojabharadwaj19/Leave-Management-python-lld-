from models.leave_balance import LeaveBalance


class LeaveBalanceRepository:
    def __init__(self):
        self._balances = {}

    def create_balance(self, employee_id, leave_type, allocated_days):
        key = (employee_id, leave_type)
        if key in self._balances:
            raise ValueError("Leave balance already exists.")
        balance = LeaveBalance(employee_id, leave_type, allocated_days)
        self._balances[key] = balance
        return balance

    def get_balance(self, employee_id, leave_type):
        balance = self._balances.get((employee_id, leave_type))
        if balance is None:
            raise ValueError("Leave balance not configured for this employee.")
        return balance

    def update(self, balance):
        self._balances[(balance.employee_id, balance.leave_type)] = balance
