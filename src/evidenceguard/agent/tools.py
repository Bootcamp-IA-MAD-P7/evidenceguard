"""Read-only tools the diary agent can call to query the database.

The agent can look up incidents but can never create, change or delete data.
"""

from collections import Counter

from langchain_core.tools import tool

from evidenceguard.diary.database import CATEGORIES, get_incidents

CATEGORY_HELP = ", ".join(CATEGORIES)


def _check_category(category: str | None) -> str | None:
    """Return an error message if the category is not valid, else None."""
    if category is not None and category not in CATEGORIES:
        return f"Unknown category '{category}'. Valid categories: {CATEGORY_HELP}."
    return None


@tool
def search_incidents(
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
) -> str:
    """Search the recorded harassment incidents.

    Use it to answer questions about what happened and when. All arguments
    are optional filters. Dates use the format YYYY-MM-DD and are inclusive.
    Valid categories: vecinal, laboral, escolar, conduccion, online.
    """
    error = _check_category(category)
    if error:
        return error
    incidents = get_incidents(start=start_date, end=end_date, category=category)
    if not incidents:
        return "No incidents found for those filters."
    lines = [f"{i['event_date']} [{i['category']}] {i['description']}" for i in incidents]
    return f"{len(incidents)} incidents:\n" + "\n".join(lines)


@tool
def count_incidents(
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
) -> str:
    """Count the recorded incidents, in total and by category.

    Use it for questions such as "how many incidents were there in
    November?". Dates use the format YYYY-MM-DD and are inclusive. Valid
    categories: vecinal, laboral, escolar, conduccion, online.
    """
    error = _check_category(category)
    if error:
        return error
    incidents = get_incidents(start=start_date, end=end_date, category=category)
    by_category = Counter(i["category"] for i in incidents)
    detail = ", ".join(f"{key}: {count}" for key, count in sorted(by_category.items()))
    return f"Total: {len(incidents)}" + (f" ({detail})" if detail else "")


TOOLS = [search_incidents, count_incidents]
