from enums.leave_status import LeaveStatus


class LeaveRepository:
    def __init__(self):
        self._requests = {}

    def save(self, request):
        self._requests[request.request_id] = request
        return request

    def find_by_id(self, request_id):
        return self._requests.get(request_id)

    def update(self, request):
        if request.request_id not in self._requests:
            raise KeyError("Leave request not found.")
        self._requests[request.request_id] = request

    def find_by_employee(self, employee_id):
        return [
            request for request in self._requests.values()
            if request.employee_id == employee_id
        ]

    def find_overlapping(self, employee_id, start_date, end_date):
        blocking_statuses = {LeaveStatus.PENDING, LeaveStatus.APPROVED}
        return [
            request for request in self._requests.values()
            if request.employee_id == employee_id
            and request.status in blocking_statuses
            and request.start_date <= end_date
            and start_date <= request.end_date
        ]
