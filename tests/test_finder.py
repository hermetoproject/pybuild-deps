"""Test cases for the finder module."""

import io
import tarfile
from pathlib import Path

import pytest

from pybuild_deps import finder
from pybuild_deps.parsers.setup_py import SetupPyParsingError


PYPROJECT_TOML = """\
[build-system]
requires = ["setuptools>=61"]
"""
VALID_SETUP_PY = "from setuptools import setup\nsetup()\n"
INVALID_SETUP_PY = "from setuptools import setup\nsetup(\n"

FIND_BUILD_DEPS_CALL = ((), {"package_name": "foo", "version": "1.0"})
COMPILE_CALL = (("foo", "1.0"), {"raise_setuppy_parsing_exc": False})


def _make_sdist(tmp_path: Path, setup_py: str) -> Path:
    tarball_path = tmp_path / "source.tar.gz"
    files = {"pyproject.toml": PYPROJECT_TOML, "setup.py": setup_py}
    with tarfile.open(tarball_path, "w:gz") as tarball:
        for name, content in files.items():
            data = content.encode()
            info = tarfile.TarInfo(f"foo-1.0/{name}")
            info.size = len(data)
            tarball.addfile(info, io.BytesIO(data))
    return tarball_path


@pytest.mark.parametrize(
    "first_call,second_call",
    [
        pytest.param(FIND_BUILD_DEPS_CALL, COMPILE_CALL, id="find-then-compile"),
        pytest.param(COMPILE_CALL, FIND_BUILD_DEPS_CALL, id="compile-then-find"),
    ],
)
def test_find_build_dependencies_shares_cache(
    tmp_path: Path, mocker, first_call, second_call
):
    """Both call conventions hit the same cache entry."""
    sdist = _make_sdist(tmp_path, VALID_SETUP_PY)
    mocker.patch.object(finder, "get_package_source", return_value=sdist)
    parse_pyproject = mocker.spy(finder, "parse_pyproject_toml")

    first_args, first_kwargs = first_call
    second_args, second_kwargs = second_call
    first_result = finder.find_build_dependencies(*first_args, **first_kwargs)
    second_result = finder.find_build_dependencies(*second_args, **second_kwargs)

    assert first_result == second_result == ["setuptools>=61"]
    assert parse_pyproject.call_count == 1


def test_find_build_dependencies_cached_setuppy_failure_raises(tmp_path: Path, mocker):
    """A setup.py failure cached by compile still raises for find-build-deps."""
    sdist = _make_sdist(tmp_path, INVALID_SETUP_PY)
    mocker.patch.object(finder, "get_package_source", return_value=sdist)
    parse_setup_py = mocker.spy(finder, "parse_setup_py")

    compile_args, compile_kwargs = COMPILE_CALL
    find_args, find_kwargs = FIND_BUILD_DEPS_CALL
    result = finder.find_build_dependencies(*compile_args, **compile_kwargs)
    assert result == ["setuptools>=61"]
    with pytest.raises(SetupPyParsingError):
        finder.find_build_dependencies(*find_args, **find_kwargs)
    assert parse_setup_py.call_count == 1
