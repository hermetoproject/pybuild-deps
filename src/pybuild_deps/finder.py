"""Find build dependencies of a python package."""

from __future__ import annotations

import tarfile

from .cache import persistent_cache
from .exceptions import NoSDistError
from .logger import log
from .parsers import parse_pyproject_toml, parse_setup_cfg, parse_setup_py
from .parsers.setup_py import SetupPyParsingError
from .source import get_package_source


def find_build_dependencies(
    package_name,
    version,
    raise_setuppy_parsing_exc=True,
    raise_no_sdist_exc=False,
) -> list[str]:
    """Find build dependencies for a given package."""
    build_dependencies, setuppy_failed = _find_build_dependencies(package_name, version)
    if setuppy_failed:
        error_msg = f"Unable to parse setup.py for package {package_name}=={version}."
        if raise_setuppy_parsing_exc:
            raise SetupPyParsingError(error_msg)
        log.error(error_msg)
    return build_dependencies


# One call site keeps the cache key stable. The setup.py failure is a flag,
# not an exception, so one cached result serves both raise modes.
@persistent_cache("find-build-deps")
def _find_build_dependencies(package_name, version) -> tuple[list[str], bool]:
    file_parser_map = {
        "pyproject.toml": parse_pyproject_toml,
        "setup.cfg": parse_setup_cfg,
        "setup.py": parse_setup_py,
    }
    log.debug(f"retrieving source for package {package_name}=={version}")
    try:
        source_path = get_package_source(package_name, version)
    except NoSDistError:
        if raise_no_sdist_exc:
            raise
        log.warning(
            f"No source distribution found for {package_name}=={version}, "
            "skipping (build requirements may be incomplete)"
        )
        return [], False
    build_dependencies = []
    setuppy_failed = False
    with tarfile.open(fileobj=source_path.open("rb")) as tarball:
        for file_name, parser in file_parser_map.items():
            root_dir = tarball.getnames()[0].split("/")[0]
            try:
                file = tarball.extractfile(f"{root_dir}/{file_name}")
            except KeyError:
                log.debug(
                    f"{file_name} file not found for package {package_name}=={version}",
                )
                continue
            log.debug(
                f"parsing file {file_name} for package {package_name}=={version}",
            )
            # utf-8-sig is required due to a very odd edge case I found with
            # package msal==1.24.1: it had a non printable character U+FEFF, which
            # was causing a SyntaxError when using ast to parse this setup.py.
            # utf-8-sig is a variant of UTF-8 invented by microsoft, so it kinda
            # makes sense this package had this encoding (msal is from microsoft).
            # No regression was found after running this with a large number of python
            # packages, so making this exception apply to all packages seem to be fine.
            file_contents = file.read().decode("utf-8-sig")
            try:
                build_dependencies += parser(file_contents)
            except SetupPyParsingError:
                setuppy_failed = True
                log.debug("{:=^80}".format(" setup.py contents "))
                log.debug(file_contents)
                log.debug("=" * 80)
    log.debug(f"found build dependencies: {build_dependencies}")
    return build_dependencies, setuppy_failed
