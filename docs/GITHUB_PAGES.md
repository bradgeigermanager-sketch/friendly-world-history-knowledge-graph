# GitHub Pages deployment

The public site is built from the repository's `site/` directory. The deployment workflow copies that directory and the canonical `data/` JSON files into a Pages artifact.

## Deployment behavior

- The workflow runs on pushes to `main` that change `site/`, `data/`, or the deployment workflow itself.
- It can also be started manually with **Actions → Deploy GitHub Pages → Run workflow**.
- Pull-request branches do not deploy publicly.
- The workflow uses GitHub's Pages artifact and deployment actions; it does not commit generated files.
- The repository's Pages publishing source must be configured as **GitHub Actions** in **Settings → Pages**. The first deployment may require that one-time setting and appropriate repository permissions.

## Expected address

For this repository under the `bradgeigermanager-sketch` account, the standard project-site address is:

`https://bradgeigermanager-sketch.github.io/friendly-world-history-knowledge-graph/`

The address becomes live only after the workflow is run against the default branch and GitHub Pages accepts the deployment. A draft PR or a push to the development branch does not publish the site.

## Local preview

Serve the repository root with any static HTTP server, then open `/site/`. The explorer fetches `../data/{nodes,edges,claims,sources}.json`; opening the HTML directly as a `file://` URL is not supported because browsers restrict local JSON fetches.
