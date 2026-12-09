"""Every timestamp is naive UTC in TIMESTAMP WITHOUT TIME ZONE, whatever SQLModel
release the host runs. SQLModel 0.0.45 maps a plain ``datetime`` field to an
aware-only type that refuses naive values; the models name their column type so
that change never reaches this package's tables."""

from datetime import datetime

from sqlalchemy import DateTime
from sqlmodel import SQLModel, select

from asas_notifications.models import Notification

from conftest import emit

_TABLES = (
    "notification",
    "notification_delivery",
    "notification_topic",
    "notification_importance",
    "notification_channel_policy",
)


def test_every_timestamp_column_is_naive():
    columns = [
        column
        for name in _TABLES
        for column in SQLModel.metadata.tables[name].columns
        if isinstance(column.type, DateTime)
    ]
    assert len(columns) == 12
    for column in columns:
        assert column.type.timezone is False, column
        assert type(column.type) is DateTime, column


def test_a_naive_value_goes_in_and_comes_back_naive(session, kind):
    emit(session, kind, [1])
    row = session.exec(select(Notification)).first()
    row.read_at = datetime(2026, 1, 2, 3, 4, 5)
    session.add(row)
    session.commit()
    session.expire_all()

    row = session.exec(select(Notification)).first()
    assert row.read_at == datetime(2026, 1, 2, 3, 4, 5)
    assert row.read_at.tzinfo is None
    assert row.created_at.tzinfo is None
