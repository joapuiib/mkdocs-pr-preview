# mkdocs-pr-preview

Preview the MkDocs (or ProperDocs) site of a pull request before merging it.

Add the label `preview` to a PR and the site is built from the PR branch and published next to the main site:

```
https://user.github.io/site/            <- main
https://user.github.io/site/my-branch/  <- PR from branch "my-branch"
```

The slug comes from the PR head branch: lowercased, with every run of non-alphanumeric characters replaced by `-`. `feature/Add_New-page` becomes `feature-add-new-page`. A comment with the preview URL is posted on the PR. Closing the PR, or removing the label, removes the preview.

## Quick start

1. In the repository, go to Settings > Pages and set Source to **GitHub Actions**.
2. Go to Settings > Environments > `github-pages` and allow deployments from PR branches (by default only `main` is allowed, so previews would be rejected).
3. Create a `preview` label in the repository.
4. Set `site_url` in `mkdocs.yml` and enable the plugin:

   ```yaml
   site_url: https://user.github.io/site/
   plugins:
     - pr-preview
   ```

5. Replace your deploy workflow with `.github/workflows/deploy.yml`:

   ```yaml
   name: deploy
   on:
     push:
       branches: [main]
     pull_request:
       types: [labeled, unlabeled, synchronize, reopened, closed]
     workflow_dispatch:

   jobs:
     deploy:
       uses: joapuiib/mkdocs-pr-preview/.github/workflows/deploy.yml@v1
       with:
         build-cmd: mkdocs build   # or "properdocs build"
   ```

6. Open a PR and add the `preview` label.

## Workflow inputs

| Input            | Default             | Description                                          |
|------------------|---------------------|------------------------------------------------------|
| `label`          | `preview`           | PR label that enables a preview                      |
| `build-cmd`      | `mkdocs build`      | Build command, without `-d`                          |
| `requirements`   | `requirements.txt`  | Requirements file of the docs site                   |
| `python-version` | `3.x`               | Python version                                       |
| `tool-spec`      | `git+https://github.com/joapuiib/mkdocs-pr-preview@v1` | pip spec used to install this tool                   |
| `comment`        | `true`              | Comment the preview URL on the PR                    |

## How it works

GitHub Pages with the "GitHub Actions" source replaces the whole site on every deploy, so a PR cannot be deployed on its own. Each run therefore rebuilds everything:

1. Build the main site from the default branch into `site/`.
2. `mkdocs-pr-preview build` lists the open PRs with the label (`gh pr list`) and builds each head into `site/<slug>/`.
3. Upload `site/` as one Pages artifact and deploy it.

Because every run recreates the full state, closing a PR or removing the label (which retriggers the workflow) is enough to remove its preview.

The plugin only matters during preview builds. When `GITHUB_HEAD_REF` is set, it rewrites `site_url` to `<site_url>/<slug>/`, so canonical links and sitemaps point to the right place. Normal builds are unchanged. Plugin options:

| Option       | Default           | Description                          |
|--------------|-------------------|--------------------------------------|
| `branch_env` | `GITHUB_HEAD_REF` | Environment variable with the branch |
| `slug`       | none              | Fixed slug, overrides the branch     |

## Limitations

- PRs from forks are skipped. Building them would run untrusted code in a job that has deploy permissions.
- Previews are built with the requirements and workflow of the default branch. A PR that changes dependencies will not see them in its preview.
- If two branches produce the same slug, the first PR wins and the others are skipped.
- Every run rebuilds main and all labeled PRs, so build time grows with the number of active previews.
- The workflow has not yet been exercised end to end on GitHub.

## Development

```bash
pip install -e '.[test]'
pytest
```
