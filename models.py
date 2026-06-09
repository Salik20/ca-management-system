from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# ==========================
# USERS
# ==========================
class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    must_change_password = db.Column(
    db.Boolean,
    default=True
)

# ==========================
# CLIENTS
# ==========================
class Client(db.Model):

    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)

    client_name = db.Column(db.String(120))

    company_name = db.Column(db.String(120))

    phone = db.Column(db.String(20))

    email = db.Column(db.String(120))

# ==========================
# WORKMASTER
# ==========================
class Workflow(db.Model):

    __tablename__ = "workflows"

    id = db.Column(db.Integer, primary_key=True)

    workflow_name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(db.Text)

# ==========================
# TASKS
# ==========================
class Task(db.Model):

    __tablename__ = "tasks"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Pending"
    )

    remarks = db.Column(
        db.Text
    )

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.id")
    )

    workflow_id = db.Column(
        db.Integer,
        db.ForeignKey("workflows.id")
    )

    employee = db.relationship(
        "User",
        foreign_keys=[employee_id]
    )

    client = db.relationship(
        "Client"
    )

    workflow = db.relationship(
        "Workflow"
    )

# ==========================
# DOCUMENTS
# ==========================
class Document(db.Model):

    __tablename__ = "documents"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    file_name = db.Column(
        db.String(255)
    )

    file_path = db.Column(
        db.String(255)
    )

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.id")
    )

    uploaded_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    client = db.relationship(
        "Client"
    )