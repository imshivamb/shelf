"""Reading statistics for the current user."""

import sqlite3

from fastapi import APIRouter
from pydantic import BaseModel

from app.auth import CurrentUser, Db
from app.services.reading import estimate_read_minutes

router = APIRouter(tags=["stats"])

LIVE_ITEMS = (
    "SELECT i.* FROM items i JOIN collections c ON c.id = i.collection_id"
    " WHERE c.owner_id = ? AND i.deleted_at IS NULL"
)


class MyStats(BaseModel):
    saved: int
    read: int
    unread: int
    minutes_read: int
    top_tags: list[str]


def top_tags(
    db: sqlite3.Connection, user_id: int, year: int | None = None, n: int = 3
) -> list[str]:
    """The user's ``n`` most used tags, optionally only on items saved in ``year``."""
    sql = (
        "SELECT t.name, COUNT(*) AS n FROM tags t JOIN item_tags it ON it.tag_id = t.id"
        " JOIN items i ON i.id = it.item_id AND i.deleted_at IS NULL"
        " JOIN collections c ON c.id = i.collection_id WHERE c.owner_id = ?"
    )
    params: list = [user_id]
    if year is not None:
        sql += " AND substr(i.created_at, 1, 4) = ?"
        params.append(str(year))
    rows = db.execute(sql + " GROUP BY t.name ORDER BY n DESC, t.name LIMIT ?", (*params, n))
    return [r["name"] for r in rows]


@router.get("/stats/me")
def my_stats(user: CurrentUser, db: Db) -> MyStats:
    """Totals across all of the user's collections."""
    items = db.execute(LIVE_ITEMS, (user["id"],)).fetchall()
    read = [i for i in items if i["read_at"]]
    return MyStats(
        saved=len(items),
        read=len(read),
        unread=len(items) - len(read),
        minutes_read=sum(estimate_read_minutes(i["word_count"]) for i in read),
        top_tags=top_tags(db, user["id"]),
    )
