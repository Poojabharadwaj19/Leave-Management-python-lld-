from abc import ABC, abstractmethod


class LeaveApprovalStrategy(ABC):
    @abstractmethod
    def authorize(self, manager, employee):
        """Raise PermissionError when the manager cannot approve this employee."""
        raise NotImplementedError
