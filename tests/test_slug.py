import pytest
from mkdocs_pr_preview.slug import slugify


@pytest.mark.parametrize("b,s", [
    ("feature/Add_New-page", "feature-add-new-page"),
    ("refs/heads/fix-typo", "fix-typo"),
    ("--weird//", "weird"),
])
def test_slugify(b, s):
    assert slugify(b) == s


def test_empty():
    with pytest.raises(ValueError):
        slugify("///")
