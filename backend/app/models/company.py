from datetime import datetime
from ..extensions import db


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    members = db.relationship(
        "CompanyMember",
        back_populates="company",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Company {self.id} {self.name}>"


class CompanyMember(db.Model):
    __tablename__ = "company_members"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")  # admin/manager/user

    company = db.relationship("Company", back_populates="members")

    __table_args__ = (db.UniqueConstraint("company_id", "user_id", name="uq_company_user"),)

    def __repr__(self) -> str:
        return f"<CompanyMember c={self.company_id} u={self.user_id} role={self.role}>"