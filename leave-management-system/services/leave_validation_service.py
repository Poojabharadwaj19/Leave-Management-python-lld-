from datetime import date


class LeaveValidationService:
    def __init__(self, leave_repository, balance_repository):
        self.leave_repository = leave_repository
        self.balance_repository = balance_repository

    @staticmethod
    def calculate_working_days(start_date: date, end_date: date) -> int:
        if not isinstance(start_date, date) or not isinstance(end_date, date):
            raise TypeError("start_date and end_date must be datetime.date values.")
        if start_date > end_date:
            raise ValueError("Start date cannot be after end date.")
        days = 0
        current = start_date
        from datetime import timedelta
        while current <= end_date:
            if current.weekday() < 5:
                days += 1
            current += timedelta(days=1)
        if days == 0:
            raise ValueError("Leave request must include at least one working day.")
        return days

    def validate_no_overlap(self, employee_id, start_date, end_date):
        overlaps = self.leave_repository.find_overlapping(
            employee_id, start_date, end_date
        )
        if overlaps:
            raise ValueError("Leave dates overlap with an existing pending or approved request.")

    def validate_balance(self, employee_id, leave_type, days):
        balance = self.balance_repository.get_balance(employee_id, leave_type)
        if balance.available_days() < days:
            raise ValueError("Insufficient leave balance.")
