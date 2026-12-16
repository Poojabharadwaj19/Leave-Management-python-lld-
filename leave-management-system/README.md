# Leave Management System (Low-Level Design)

A Python-based Leave Management System demonstrating Object-Oriented Programming, SOLID principles, and common design patterns. Employees can apply for leave, view balances, and cancel pending requests. Managers can approve or reject requests, while HR administrators can manage leave policies and allocations.

## Requirements

- Support Casual, Sick, and Earned leave.
- Employees can apply for leave and view their leave balances and history.
- Employees can cancel pending leave requests.
- Managers can approve or reject requests belonging to their direct reports.
- Validate date ranges, leave balances, and overlapping requests.
- Deduct leave only after approval.
- HR administrators can configure leave policies and allocate balances.
- Record every leave request and its current status.
- Allow new leave types and approval strategies to be added with minimal changes.

## Assumptions

- Each employee has at most one reporting manager.
- Each employee has a separate balance for each leave type.
- Leave duration is calculated in working days (Monday-Friday); public holidays are not included in this starter implementation.
- Only pending requests can be approved, rejected, or cancelled.
- Pending and approved requests block overlapping dates.
- A manager can approve or reject only requests submitted by their direct reports.
- The in-memory repositories are used for this LLD exercise; production persistence and transactions would be database responsibilities.

## Design

| Class | Responsibility | Pattern / concept |
|---|---|---|
| `Employee` | Stores employee identity and reporting-manager relationship | Dataclass |
| `Manager` | Represents an employee with approval responsibility | Inheritance |
| `HRAdmin` | Represents an employee with policy-management responsibility | Inheritance |
| `LeaveRequest` | Stores dates, leave type, duration, status and decision details | Domain model |
| `LeaveBalance` | Tracks allocated and used leave days | Domain model |
| `LeavePolicy` | Defines the allocation for a leave type | Policy object |
| `LeaveType` | `CASUAL`, `SICK`, `EARNED` | Enum |
| `LeaveStatus` | `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED` | Enum |
| `LeaveRepository` | Stores and retrieves leave requests | Repository |
| `EmployeeRepository` | Stores and retrieves employees | Repository |
| `LeaveBalanceRepository` | Stores and retrieves balances | Repository |
| `LeaveValidationService` | Validates dates, balance and overlaps | Service |
| `LeaveApprovalStrategy` | Defines the approval contract | Strategy |
| `ManagerApprovalStrategy` | Implements manager authorization | Strategy |
| `LeaveService` | Applies for, cancels and retrieves leave requests | Service / Facade |
| `ApprovalService` | Approves or rejects pending requests | Service |
| `NotificationService` | Provides a notification abstraction and demo implementation | Observer-style extension point |
| `LeavePolicyService` | Creates policies and allocates leave | Service |

## Class diagram

```mermaid
classDiagram
    class Employee {
        +str employee_id
        +str name
        +str email
        +str manager_id
    }
    class Manager {
        +approve_leave(request_id)
        +reject_leave(request_id, reason)
    }
    class HRAdmin {
        +manage_leave_policy()
    }
    class LeaveRequest {
        +str request_id
        +str employee_id
        +LeaveType leave_type
        +date start_date
        +date end_date
        +int total_days
        +LeaveStatus status
        +approve()
        +reject(reason)
        +cancel()
    }
    class LeaveBalance {
        +str employee_id
        +LeaveType leave_type
        +int allocated_days
        +int used_days
        +available_days()
        +deduct(days)
        +credit(days)
    }
    class LeavePolicy {
        +LeaveType leave_type
        +int annual_allocation
    }
    class LeaveType {
        <<enumeration>>
        CASUAL
        SICK
        EARNED
    }
    class LeaveStatus {
        <<enumeration>>
        PENDING
        APPROVED
        REJECTED
        CANCELLED
    }
    class LeaveApprovalStrategy {
        <<abstract>>
        +authorize(manager, employee)
    }
    class ManagerApprovalStrategy {
        +authorize(manager, employee)
    }
    class LeaveService {
        +apply_leave(employee_id, leave_type, start_date, end_date)
        +cancel_leave(request_id, employee_id)
        +get_leave_history(employee_id)
    }
    class ApprovalService {
        +approve_leave(request_id, manager_id)
        +reject_leave(request_id, manager_id, reason)
    }
    class LeaveValidationService {
        +validate_dates(start_date, end_date)
        +validate_balance(employee_id, leave_type, days)
        +check_overlap(employee_id, start_date, end_date)
    }
    class EmployeeRepository
    class LeaveRepository
    class LeaveBalanceRepository
    class NotificationService

    Employee <|-- Manager
    Employee <|-- HRAdmin
    LeaveRequest --> LeaveType
    LeaveRequest --> LeaveStatus
    LeaveBalance --> LeaveType
    LeavePolicy --> LeaveType
    LeaveApprovalStrategy <|.. ManagerApprovalStrategy
    LeaveService --> LeaveValidationService
    LeaveService --> LeaveRepository
    LeaveService --> LeaveBalanceRepository
    LeaveService --> NotificationService
    ApprovalService --> LeaveApprovalStrategy
    ApprovalService --> LeaveRepository
    ApprovalService --> EmployeeRepository
    ApprovalService --> LeaveBalanceRepository
    ApprovalService --> NotificationService
    LeaveValidationService --> LeaveRepository
    LeaveValidationService --> LeaveBalanceRepository
```

## Design patterns and principles

### Strategy Pattern

`LeaveApprovalStrategy` defines an approval authorization contract. `ManagerApprovalStrategy` implements the direct-report manager rule. A future multi-level or HR approval strategy can be added without rewriting the approval workflow.

### Repository Pattern

Repositories isolate storage from business logic. The current in-memory implementation can be replaced by database-backed repositories while keeping service-level code largely unchanged.

### Service / Facade

`LeaveService` exposes a simple API for applying, cancelling and viewing leave. It coordinates validation, repositories and notifications rather than exposing those internals to callers.

### Observer-style notifications

`NotificationService` is an extension point for notifying employees and managers. A production implementation could publish events to email, SMS, push or a message broker.

### SOLID

- **SRP:** Models, repositories, validation and workflows have separate responsibilities.
- **OCP:** New approval strategies and leave types can be added with limited changes.
- **LSP:** Concrete approval strategies can be used through the strategy abstraction.
- **ISP:** The approval strategy exposes only the authorization operation it needs.
- **DIP:** `ApprovalService` depends on the strategy abstraction.

## Flow of `apply_leave()`

1. The employee submits a leave type and date range.
2. The service validates the employee and date range.
3. Working days are calculated (weekends excluded).
4. The service checks the available balance.
5. The service checks pending and approved requests for date overlap.
6. A request is saved with `PENDING` status.
7. The reporting manager is notified.
8. No balance is deducted at this stage.

## Flow of `approve_leave()`

1. The manager selects a pending request.
2. The approval service loads the request and employee.
3. The approval strategy verifies that the manager is the employee's reporting manager.
4. The service rechecks the balance.
5. The balance is deducted and the request is marked `APPROVED`.
6. The employee is notified.

In a database-backed implementation, balance deduction and status update must occur in one database transaction. The in-memory demo illustrates the business flow but does not provide database-level concurrency guarantees.

## Run it

Requires Python 3.9 or newer. No third-party packages are required.

From the extracted project directory:

```bash
python main.py
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Usage

```python
from datetime import date

from enums.leave_type import LeaveType
from models.employee import Employee
from models.manager import Manager
from repositories.employee_repository import EmployeeRepository
from repositories.leave_repository import LeaveRepository
from repositories.leave_balance_repository import LeaveBalanceRepository
from services.leave_validation_service import LeaveValidationService
from services.notification_service import NotificationService
from services.leave_service import LeaveService
from services.approval_service import ApprovalService
from strategies.manager_approval_strategy import ManagerApprovalStrategy

employees = EmployeeRepository()
leaves = LeaveRepository()
balances = LeaveBalanceRepository()
notifications = NotificationService()

manager = Manager("M101", "Rahul", "rahul@company.com")
employee = Employee("E101", "Pooja", "pooja@company.com", manager_id="M101")
employees.save(manager)
employees.save(employee)
balances.create_balance("E101", LeaveType.CASUAL, 12)

validation = LeaveValidationService(leaves, balances)
leave_service = LeaveService(employees, leaves, balances, validation, notifications)
approval_service = ApprovalService(
    employees, leaves, balances, ManagerApprovalStrategy(), notifications
)

request = leave_service.apply_leave(
    "E101", LeaveType.CASUAL, date(2027, 1, 4), date(2027, 1, 5)
)
approval_service.approve_leave(request.request_id, "M101")
print(leave_service.get_leave_history("E101"))
```

## Design notes and possible extensions

- **Balance accounting:** Leave is deducted only when approved.
- **Overlap rule:** Pending and approved requests block overlapping dates. Rejected and cancelled requests do not.
- **Working days:** Saturday and Sunday are excluded. A holiday calendar can be injected into the working-day calculator later.
- **Storage:** Repositories are in-memory and intended for an LLD demonstration.
- **Concurrency:** Production code needs database transactions, row-level locking or optimistic concurrency control.
- **Auditability:** A production system should retain status-transition history rather than only the current status.
- **Notifications:** The demo notification service prints messages; it can be replaced by real adapters.

### Possible enhancements

- Half-day leave.
- Public holiday calendar.
- Compensatory off and work-from-home requests.
- Leave carry-forward and encashment.
- Multi-level approval.
- Delegated approvers.
- Audit log and reporting.
- Persistent SQL database and REST API.

## Technologies

- Python 3.9+
- Object-Oriented Programming
- Dataclasses and Enum
- Abstract Base Classes
- SOLID principles
- Strategy and Repository patterns
- Mermaid diagrams
- Python `unittest`
