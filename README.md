# Scientific software documentation

This repository publishes Sphinx manuals at [nncarlson.github.io](https://nncarlson.github.io/).
Each library keeps its documentation sources in its own repository. The
`site/` directory holds the published HTML, including historical releases.

## Publish a manual

1. Open [Publish documentation](https://github.com/nncarlson/nncarlson.github.io/actions/workflows/publish.yml)
   and choose **Run workflow** on `main`.
2. Enter a project key from `projects.toml`, such as `parameter-list`.
3. Enter `dev` to refresh the development preview or an existing release
   tag such as `v1.0.0` to publish a permanent version.

Previews live at `/preview/<project>/dev/`. They leave the project's
release URL alone. Before publishing the first release, coordinate the
handoff from any existing site using the same URL.

Releases live at `/<project>/vX.Y.Z/`. The project URL redirects to
the highest numbered release. The workflow refuses to overwrite a release.
Each build records the source commit in `revision.txt`.

The workflow commits the generated site to this repository, then deploys
it. To retry a deployment without rebuilding, run **Deploy documentation
site** on `main`. Pushes to `site/` also deploy the site.

## Sidebar version selector

The publisher adds links to the shared stylesheet and script when it archives
a Furo manual. The selector appears below the sidebar title. It reads
`/versions.json` on each visit, so publishing a new version updates the choices
in older manuals without rebuilding them. With only one version published,
the selector displays that version and stays disabled.

Switching versions keeps the current page and section when possible. If the
page is missing, the selector opens the selected manual's home page.

## Add a project

Add a table to `projects.toml` for a trusted public repository. Use a
lowercase URL-safe project key. Specify the display name, GitHub repository,
development branch, and Sphinx source directory. That directory must contain
`conf.py` and `requirements.txt`. Try a development preview first.
