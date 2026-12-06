import re


def slugify(branch: str) -> str:
    """feature/Add_New-page -> feature-add-new-page"""
    slug = re.sub(r"^refs/heads/", "", branch.strip())
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
    if not slug:
        raise ValueError(f"cannot derive slug from branch {branch!r}")
    return slug
