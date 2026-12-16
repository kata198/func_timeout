#!/usr/bin/env python
# vim: set ts=4 sw=4 expandtab :

'''
    Copyright (c) 2017 Tim Savannah All Rights Reserved.

    Licensed under the Lesser GNU Public License Version 3, LGPLv3. You should have recieved a copy of this with the source distribution as
    LICENSE, otherwise it is available at https://github.com/kata198/func_timeout/LICENSE
'''

import ast
import os

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None


REPO_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), os.pardir, os.pardir)
)


def _load_build_system(pyprojectPath):
    if tomllib is not None:
        with open(pyprojectPath, 'rb') as f:
            data = tomllib.load(f)
        return data.get('build-system', {})

    buildSystem = {}
    inBuildSystem = False
    with open(pyprojectPath, 'rt') as f:
        for rawLine in f:
            line = rawLine.strip()
            if not line or line.startswith('#'):
                continue
            if line.startswith('[') and line.endswith(']'):
                inBuildSystem = line == '[build-system]'
                continue
            if inBuildSystem and '=' in line:
                key, value = line.split('=', 1)
                buildSystem[key.strip()] = ast.literal_eval(value.strip())
    return buildSystem


class TestPackaging(object):
    '''
        TestPackaging - Verify PEP 517 build configuration
    '''

    def test_pyproject_build_system(self):
        pyprojectPath = os.path.join(REPO_ROOT, 'pyproject.toml')
        assert os.path.isfile(pyprojectPath), (
            'Expected pyproject.toml at repository root for PEP 517 builds'
        )

        buildSystem = _load_build_system(pyprojectPath)
        assert buildSystem.get('build-backend') == 'setuptools.build_meta'
        requires = buildSystem.get('requires', [])
        assert any(req.startswith('setuptools') for req in requires)
        assert any(req.startswith('wheel') for req in requires)

        manifestPath = os.path.join(REPO_ROOT, 'MANIFEST.in')
        with open(manifestPath, 'rt') as f:
            manifestLines = [line.strip() for line in f]
        assert 'include pyproject.toml' in manifestLines
