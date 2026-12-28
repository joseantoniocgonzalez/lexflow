from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Client(db.Model):
    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)

    client_type = db.Column(
        db.String(20), nullable=False, default="individual"
    )

    name = db.Column(db.String(200), nullable=False, index=True)
    tax_id = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(254), index=True)
    phone = db.Column(db.String(30))
    address = db.Column(db.String(255))
    city = db.Column(db.String(100))
    postal_code = db.Column(db.String(10))
    province = db.Column(db.String(100))
    notes = db.Column(db.Text)

    is_active = db.Column(
        db.Boolean, nullable=False, default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        onupdate=db.func.now(),
        nullable=False
    )

    __table_args__ = (
        db.CheckConstraint(
            "client_type IN ('individual', 'company')",
            name="ck_clients_client_type"
        ),
    )


class Case(db.Model):
    __tablename__ = "cases"

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    title = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text)

    jurisdiction = db.Column(db.String(50), nullable=False)
    procedure_type = db.Column(db.String(150))
    court = db.Column(db.String(200))
    court_reference = db.Column(db.String(100))
    opposing_party = db.Column(db.String(200))

    status = db.Column(
        db.String(30),
        nullable=False,
        default="open",
        index=True
    )

    priority = db.Column(
        db.String(20),
        nullable=False,
        default="normal"
    )

    opening_date = db.Column(db.Date, nullable=False)
    closing_date = db.Column(db.Date)
    next_deadline = db.Column(db.Date, index=True)

    notes = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        onupdate=db.func.now(),
        nullable=False
    )

    client = db.relationship(
        "Client",
        backref=db.backref("cases", lazy="select", passive_deletes="all")
    )

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('open', 'in_progress', 'suspended', 'closed', 'archived')",
            name="ck_cases_status"
        ),
        db.CheckConstraint(
            "priority IN ('low', 'normal', 'high', 'urgent')",
            name="ck_cases_priority"
        ),
        db.CheckConstraint(
            "closing_date IS NULL OR closing_date >= opening_date",
            name="ck_cases_dates"
        ),
    )

    @property
    def reference(self):
        return f"EXP-{self.created_at.year}-{self.id:04d}"


class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)

    original_name = db.Column(
        db.String(255), nullable=False, index=True
    )

    stored_name = db.Column(
        db.String(255), nullable=False, unique=True
    )

    mime_type = db.Column(db.String(150), nullable=False)
    file_size = db.Column(db.BigInteger, nullable=False)

    category = db.Column(
        db.String(50), nullable=False, default="other"
    )

    description = db.Column(db.Text)

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.id", ondelete="RESTRICT"),
        index=True
    )

    case_id = db.Column(
        db.Integer,
        db.ForeignKey("cases.id", ondelete="RESTRICT"),
        index=True
    )

    uploaded_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    client = db.relationship(
        "Client",
        backref=db.backref("documents", passive_deletes="all")
    )

    case = db.relationship(
        "Case",
        backref=db.backref("documents", passive_deletes="all")
    )

    uploader = db.relationship("User")

    __table_args__ = (
        db.CheckConstraint(
            "(client_id IS NOT NULL) <> (case_id IS NOT NULL)",
            name="ck_documents_single_owner"
        ),
        db.CheckConstraint(
            "file_size > 0",
            name="ck_documents_positive_size"
        ),
    )


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("cases.id", ondelete="RESTRICT"),
                        nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    notes = db.Column(db.Text)
    priority = db.Column(db.String(20), nullable=False, default="normal")
    due_date = db.Column(db.Date, nullable=False)
    completed_at = db.Column(db.DateTime(timezone=True))
    created_at = db.Column(db.DateTime(timezone=True), nullable=False,
                           server_default=db.func.now())
    case = db.relationship("Case")

    __table_args__ = (
        db.Index("ix_tasks_schedule", "completed_at", "due_date"),
        db.CheckConstraint("priority IN ('low', 'normal', 'high', 'urgent')",
                           name="ck_tasks_priority"),
    )
