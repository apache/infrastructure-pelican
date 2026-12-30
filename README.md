Title: README

## Tools for using Pelican at the ASF

The infrastructure-pelican repository provides a customized process
for working with Pelican-based websites at the ASF.

See the <a href="https://infra.apache.org/asf-pelican-gettingstarted.html" target="_blank">getting started guide</a> for working with the ASF Pelican template.

## Running Local Preview Builds

See the instructions for <a href="https://infra.apache.org/asf-pelican-local.html" target="_blank">local Pelican builds</a>.

Contact `users@infra.apache.org` for any questions or comments.

## Repository layout

- `bin/buildsite.py` builds a local directory or a site checked out from Git.
- `plugins/` contains the ASF Pelican extensions. See [the plugin guide](plugins/README.md).
- `pelicanconf.md` describes the YAML site configuration.
- `tests/` contains fixture sites and scripts for exercising build hooks and plugins.
- `DOCKER.md` documents the container-based preview workflow.

## Local development

For a container preview, follow [DOCKER.md](DOCKER.md). To build from a
checkout directly, install the Python packages in `requirements.txt` and
the system dependencies for your platform. Sites using the GFM plugin also
need the cmark-gfm library. `bin/build-cmark.sh` builds it and prints the
`LIBCMARKDIR` setting to export.

From a site directory containing `pelicanconf.yaml` and `content/`, run:

```sh
/path/to/infrastructure-pelican/bin/buildsite.py dir --listen
```

Use `bin/buildsite.py dir --help` for output and content directory options.
The build-hook fixtures can be run from `tests/postrun/` with
`bash runtest.sh` after installing the build dependencies.
