class NotificationService:
    """Simple notification adapter; replace with email/SMS/push integrations."""

    def notify_employee(self, employee, message):
        print(f"[Notification to {employee.email}] {message}")

    def notify_manager(self, manager, request):
        print(
            f"[Notification to {manager.email}] "
            f"Leave request {request.request_id} needs review."
        )
