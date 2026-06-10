from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import ForeignKey
from sqlalchemy import DateTime
from datetime import datetime

from app.database.database import Base


class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String)

    city = Column(String)

    interests = Column(String)


class Event(Base):

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String)

    category = Column(String)

    city = Column(String)


class Interaction(Base):

    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    event_id = Column(
        Integer,
        ForeignKey("events.id")
    )

    interaction_type = Column(String)

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )


class Community(Base):
    __tablename__ = "communities"

    id = Column(Integer, primary_key=True)

    name = Column(String)

    category = Column(String)

    city = Column(String)

    description = Column(String)


class UserEventInteraction(Base):
    __tablename__ = "user_event_interactions"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer)

    event_id = Column(Integer)

    action = Column(String)

    timestamp = Column(DateTime)
