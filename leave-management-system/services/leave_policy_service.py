class LeavePolicyService:
    def __init__(self):
        self._policies = {}

    def create_or_update_policy(self, policy):
        self._policies[policy.leave_type] = policy

    def get_policy(self, leave_type):
        return self._policies.get(leave_type)

    def allocate_leave(self, balance_repository, employee_id, leave_type):
        policy = self.get_policy(leave_type)
        if policy is None:
            raise ValueError("Leave policy not configured.")
        return balance_repository.create_balance(
            employee_id, leave_type, policy.annual_allocation
        )
