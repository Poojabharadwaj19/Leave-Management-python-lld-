class EmployeeRepository:
    def __init__(self):
        self._employees = {}

    def save(self, employee):
        self._employees[employee.employee_id] = employee

    def find_by_id(self, employee_id):
        return self._employees.get(employee_id)
