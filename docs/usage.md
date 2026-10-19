# Usage

```{eval-rst}
.. click:: pybuild_deps.__main__:cli
    :prog: pybuild-deps
    :nested: full
```

## Package indexes

`pybuild-deps compile` resolves build dependencies with [uv]. Index options in
the requirements file (`--index-url`, `--extra-index-url`, `--find-links` and
so on) are used for resolution and recorded in the output. As with pip, the
best version from all indexes is used: pybuild-deps sets uv's index strategy
to `unsafe-best-match`. Set `UV_INDEX_STRATEGY` to use another one, like
`first-index`. See [uv's index strategy docs].

pip configuration files (`pip.conf`) are not read. The common pip index
environment variables `PIP_INDEX_URL`, `PIP_EXTRA_INDEX_URL`, and
`PIP_FIND_LINKS` are mapped to their uv equivalents; set the `UV_*` variables
directly when both forms are present. As with pip, an `--index-url` in the
requirements file wins over `PIP_INDEX_URL`. `UV_*` variables follow uv's rules
instead, so `UV_INDEX_URL` wins over the file. `PIP_FIND_LINKS` uses spaces
between locations; pybuild-deps converts it to uv's comma-separated
`UV_FIND_LINKS` form. A true `PIP_NO_INDEX` value is passed to uv as
`--no-index`. Other pip variables, like `PIP_TRUSTED_HOST`, `PIP_CERT` or
`PIP_PRE`, are ignored, while other `UV_*` variables, like `UV_RESOLUTION` or
`UV_EXCLUDE_NEWER`, change the resolution. Environment variables affect
resolution only; only options from input requirements files are copied to the
generated output. uv configuration files (`uv.toml`, `[tool.uv]`) are ignored,
so the result doesn't depend on the directory pybuild-deps runs from.

`--pre` in a requirements file allows pre-releases, as with pip. uv uses the
system certificate store, as pip does, so indexes behind a private certificate
authority work without extra settings.

Source archives for named packages are downloaded from PyPI by default. Remote
direct URLs and pinned VCS requirements are also supported.

[uv]: https://docs.astral.sh/uv/
[uv's index strategy docs]: https://docs.astral.sh/uv/concepts/indexes/#searching-across-multiple-indexes
