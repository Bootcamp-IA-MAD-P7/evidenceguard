from collections import Counter
from datetime import date

from fastapi import APIRouter, HTTPException

from evidenceguard.api.schemas import Category, MonthCount, Stats
from evidenceguard.diary.database import CATEGORIES, get_incidents

router = APIRouter(tags=["Stats"])


@router.get("/stats", response_model=Stats)
def get_stats(
    start: date | None = None,
    end: date | None = None,
    category: Category | None = None,
) -> Stats:
    """Return incident counts by category and by month, for the dashboard."""
    if start and end and start > end:
        raise HTTPException(status_code=400, detail="start must be before end")
    incidents = get_incidents(
        start=start.isoformat() if start else None,
        end=end.isoformat() if end else None,
        category=category.value if category else None,
    )
    by_category = Counter(incident["category"] for incident in incidents)
    # event_date is YYYY-MM-DD, so its first 7 characters are the month.
    by_month = Counter(incident["event_date"][:7] for incident in incidents)
    return Stats(
        total=len(incidents),
        by_category={key: by_category.get(key, 0) for key in CATEGORIES},
        by_month=[
            MonthCount(month=month, count=count)
            for month, count in sorted(by_month.items())
        ],
    )
