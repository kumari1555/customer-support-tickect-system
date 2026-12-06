# CUSTOMER SUPPORT TICKET SYSTEM

## Abstract
The Customer Support Ticket System is a web-based application designed to simplify communication between customers and an organization's support team. Customers can register, log in, create support tickets, track ticket status, exchange messages with support agents and provide feedback after issue resolution. Administrators can view all tickets, assign tickets to agents, manage user roles and monitor basic reports. Support agents can view assigned tickets, communicate with customers and update ticket status. The system is developed using HTML, CSS, Bootstrap and JavaScript for the frontend, Python Flask for the backend and SQLite for data storage. Passwords are stored using secure password hashing. The application provides a simple, centralized and organized method for handling customer issues.

## Objectives
1. Provide a simple platform for customers to submit issues.
2. Allow customers to track ticket progress.
3. Enable administrators to assign and monitor support requests.
4. Help agents communicate with customers and resolve issues.
5. Maintain ticket messages and feedback in a database.
6. Provide search, filtering and basic reports.

## Existing System
In a manual support process, customers may contact an organization through phone calls, emails or in-person visits. Requests can be scattered across different channels, making it difficult to track progress, assign responsibility and maintain history. Manual follow-up may also take time.

## Proposed System
The proposed system stores customer requests in a centralized database. Each request receives an automatically generated ticket ID. Admins can assign tickets to agents, agents can respond and update status, and customers can monitor progress online. This improves organization, visibility and accountability.

## Modules
- Authentication: registration, login, logout and password hashing.
- Customer: create tickets, view own tickets, reply and submit feedback.
- Administrator: view all tickets, assign agents, update user roles, delete tickets and view reports.
- Support Agent: view assigned tickets, reply and update status.
- Search and Filter: search by ticket ID or keyword and filter by status, priority and category.

## Software Requirements
- Operating System: Windows 10/11, Linux or macOS
- Frontend: HTML5, CSS3, Bootstrap 5, JavaScript
- Backend: Python 3.9+, Flask
- Database: SQLite
- IDE: Visual Studio Code
- Browser: Google Chrome

## Hardware Requirements
- Processor: Dual-core or better
- RAM: 4 GB minimum (8 GB recommended)
- Storage: 200 MB free space for project and dependencies
- Display: 1366 × 768 or higher recommended

## Database Design
- Users: stores user name, email, hashed password and role.
- Categories: stores ticket categories.
- Tickets: stores customer, assigned agent, subject, description, category, priority and status.
- Ticket_Messages: stores conversation messages for each ticket.
- Feedback: stores one customer rating and comment per ticket.

### Relationships
- One User (customer) can create many Tickets.
- One User (agent) can be assigned many Tickets.
- One Ticket can contain many Ticket_Messages.
- One User can write many Ticket_Messages.
- One Ticket can have zero or one Feedback record.

## ER Diagram
```mermaid
erDiagram
  USERS ||--o{ TICKETS : creates
  USERS o|--o{ TICKETS : assigned_to
  USERS ||--o{ TICKET_MESSAGES : writes
  TICKETS ||--o{ TICKET_MESSAGES : contains
  USERS ||--o{ FEEDBACK : submits
  TICKETS ||--o| FEEDBACK : receives
  USERS {
    int id PK
    string name
    string email
    string password
    string role
  }
  TICKETS {
    int id PK
    int user_id FK
    int agent_id FK
    string subject
    string category
    string priority
    string status
  }
  TICKET_MESSAGES {
    int id PK
    int ticket_id FK
    int user_id FK
    string message
  }
  FEEDBACK {
    int id PK
    int ticket_id FK
    int user_id FK
    int rating
    string comment
  }
```

## Data Flow Diagram (Level 0)
```mermaid
flowchart LR
  C[Customer] -->|Register, login, ticket, reply| S((Customer Support Ticket System))
  A[Administrator] -->|Assign, manage, reports| S
  G[Support Agent] -->|Replies, status updates| S
  S <-->|Store and retrieve| D[(SQLite Database)]
  S -->|Ticket status and replies| C
  S -->|Assigned tickets| G
  S -->|Reports| A
```

## Testing
1. Register a new customer with a unique email.
2. Log in using the new customer account.
3. Create a ticket and verify that it appears on the customer dashboard.
4. Log in as admin and open the ticket.
5. Assign the ticket to the demo support agent.
6. Log in as agent and verify the assigned ticket is visible.
7. Reply to the ticket and change its status to Resolved.
8. Log in as customer, verify the reply and submit a rating.
9. Test search by ticket ID and filters.
10. Verify that customers cannot access another customer's ticket and agents cannot access tickets not assigned to them.

## Output Screenshots Guidance
Capture screenshots of:
- Home page
- Registration and login pages
- Customer dashboard
- Create ticket form
- Ticket details and conversation
- Admin dashboard and assignment
- Agent dashboard
- Reports and feedback

## Future Enhancements
- Email and SMS notifications
- File attachments
- Live chat
- SLA and escalation management
- Advanced analytics and exportable reports
- MySQL deployment and cloud hosting

## Conclusion
The Customer Support Ticket System provides a simple and centralized way to manage customer issues. It supports customer registration, ticket creation, role-based ticket handling, agent communication, status tracking and feedback. The project demonstrates the practical use of frontend technologies, Python Flask and relational database concepts in a real-world application.
