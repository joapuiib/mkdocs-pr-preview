import os

try:
    from properdocs.config import config_options as c
    from properdocs.config.base import Config
    from properdocs.plugins import BasePlugin
except ImportError:
    from mkdocs.config import config_options as c
    from mkdocs.config.base import Config
    from mkdocs.plugins import BasePlugin

from .slug import slugify


class PRPreviewConfig(Config):
    # Env var holding the PR head branch (set by GitHub Actions on pull_request events).
    branch_env = c.Type(str, default="GITHUB_HEAD_REF")
    # Overrides the slug entirely (e.g. "pr-12").
    slug = c.Optional(c.Type(str))


class PRPreviewPlugin(BasePlugin[PRPreviewConfig]):
    """When building a PR (branch env var set), rewrite site_url to <site_url>/<slug>/."""

    def on_config(self, config):
        branch = os.environ.get(self.config.branch_env, "")
        slug = self.config.slug or (slugify(branch) if branch else "")
        if not slug:
            return config  # normal build, untouched
        base = (config.get("site_url") or "").rstrip("/")
        if not base:
            raise ValueError("pr-preview: site_url must be set in mkdocs.yml")
        config["site_url"] = f"{base}/{slug}/"
        # Keep MkDocs' derived site_dir-relative URLs consistent.
        return config
