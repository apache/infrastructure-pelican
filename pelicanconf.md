# Configuring Pelican ASF

`buildsite.py` reads `pelicanconf.yaml` and generates the Pelican settings
from `bin/pelican.auto.ezt`. See also the
[ASF configuration guide](https://infra.apache.org/asf-pelican-config.html).

## Site and content

```yaml
site:
  name: Example
  domain: example.apache.org
  description: Example project
  logo: images/logo.svg
  repository: https://github.com/apache/example
  trademarks: Apache and the Apache feather logo are trademarks
  content:
    pages: pages
    static_dirs: [images, downloads]
  index: '**'
theme: theme/apache
debug: false
plugins:
  use: [gfm, asfindex]
```

The `site` values provide the site name, domain, description, logo path,
repository and trademark text. `content.pages` selects the directory for
pages and `content.static_dirs` lists directories to copy as static content
(default `[.]`). `theme` is relative to the source directory and defaults
to `theme/apache`. `debug` defaults to false.

With the `asfindex` plugin enabled, `site.index` sets the scope of the
`SITE_INDEX` template variable. Use `'**'` to include all pages or a
path prefix to limit the listing. Omit the key if the index is not needed.

`plugins.paths` adds plugin directories relative to the source directory.
`plugins.use` selects plugins; the default is `[gfm]`. The build also adds
plugins needed by enabled options.

## Setup commands

```yaml
setup:
  run:
    - /bin/bash prepare.sh
  postrun:
    - /bin/bash finish.sh
  ignore: ['*.tmp']
  copy: [assets]
```

`run` commands execute at Pelican initialization and `postrun` commands at
finalization. Each entry is split into arguments with `shlex.split`; use an
explicit shell if shell syntax is needed. A failing command stops the build.
Postrun commands receive Pelican settings as `PELICAN_` environment variables,
except for `ASF_DATA`. `ignore` supplies file patterns to exclude and `copy`
lists paths for the copy plugin. For `setup.data`, see the data format in
[PLUGIN_ARCH.md](plugins/PLUGIN_ARCH.md).

## Optional settings

`genid` enables the asfgenid plugin. Its boolean options are `unsafe`,
`metadata`, `elements`, `permalinks` and `tables`; `headings_depth` and
`toc_depth` enable heading and table-of-contents processing respectively.

`plugins.sitemap` enables the sitemap plugin and expects `exclude`,
`format`, `priorities` and `changefreqs`. Both of the latter mappings must
contain `articles`, `indexes` and `pages`. The generated values follow
Pelican's sitemap settings.
