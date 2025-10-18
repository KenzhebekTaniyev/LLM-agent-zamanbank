# app/models.py
from sqlalchemy import Column, Integer, String, Numeric, Text, Date, Boolean, JSON, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    phone = Column(Text)
    balance = Column(Numeric(15, 2), default=0)
    created_at = Column(TIMESTAMP, server_default="now()")

    # existing relationships
    messages = relationship("Message", back_populates="user", cascade="all, delete")
    goals = relationship("FinancialGoal", back_populates="user", cascade="all, delete")
    accounts = relationship("Account", back_populates="user", cascade="all, delete")
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete")

    # 🧠 add this line
    knowledge_embeddings = relationship("KnowledgeEmbedding", back_populates="user", cascade="all, delete")

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    sender = Column(String)
    content = Column(Text)
    function_name = Column(Text)
    function_args = Column(JSON)
    function_result = Column(JSON)
    created_at = Column(TIMESTAMP, server_default="now()")

    user = relationship("User", back_populates="messages")

class FinancialGoal(Base):
    __tablename__ = "financial_goals"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    title = Column(Text, nullable=False)
    target_amount = Column(Numeric(15,2))
    current_amount = Column(Numeric(15,2), default=0)
    deadline = Column(Date)
    created_at = Column(TIMESTAMP, server_default="now()")
    updated_at = Column(TIMESTAMP, server_default="now()")
    user = relationship("User", back_populates="goals")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    type = Column(String)
    description = Column(Text)
    interest_rate = Column(Numeric(5,2))
    term_months = Column(Integer)
    sharia_compliant = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default="now()")
    accounts = relationship("Account", back_populates="product")

class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    product_id = Column(Integer, ForeignKey("products.id"))
    type = Column(String)
    balance = Column(Numeric(15,2), default=0)
    currency = Column(String, default="KZT")
    created_at = Column(TIMESTAMP, server_default="now()")

    user = relationship("User", back_populates="accounts")
    product = relationship("Product", back_populates="accounts")
    transactions_from = relationship("Transaction", foreign_keys="[Transaction.from_account_id]")
    transactions_to = relationship("Transaction", foreign_keys="[Transaction.to_account_id]")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    from_account_id = Column(Integer, ForeignKey("accounts.id"))
    to_account_id = Column(Integer, ForeignKey("accounts.id"))
    amount = Column(Numeric(15,2))
    description = Column(Text)
    created_at = Column(TIMESTAMP, server_default="now()")

    user = relationship("User", back_populates="transactions")

class KnowledgeEmbedding(Base):
    __tablename__ = "knowledge_embeddings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))  # ✅ new link
    source = Column(Text)
    content = Column(Text)
    embedding = Column(Vector(768))
    meta = Column(JSON)
    created_at = Column(TIMESTAMP, server_default="now()")

    user = relationship("User", back_populates="knowledge_embeddings")
