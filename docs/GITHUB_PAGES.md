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

Serve the repository root with any static HTTP server, then open `/site/`. The explorer fetches `data/{nodes,edges,claims,sources,research_gaps}.json`; opening the HTML directly as a `file://` URL is not supported because browsers restrict local JSON fetches.

## Published interface components

The Pages site currently includes:
- Interactive entity/relationship graph.
- Timeline generated from numeric year bounds in node temporal records. Negative years are BCE; dates are approximate where the record says so. Missing bounds are not inferred.
- Schematic coordinate plot for place records with location metadata. Each marker includes its precision and note. Regional centroids are not precise locations, and the plot is not a historical boundary map.
- Coverage/evidence dashboard reporting dataset counts and missing metadata, plus the structured research-gap agenda. These diagnostics do not establish that the dataset is historically representative or complete.

The site reads canonical JSON from `data/`; do not maintain a separate manually edited copy of the same records under `site/`.
