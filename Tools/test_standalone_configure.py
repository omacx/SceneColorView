#!/usr/bin/env python3
"""Run real CMake with O3DE target stubs to test per-project installation."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

GEM = pathlib.Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which('cmake'), 'CMake is not installed')
class StandaloneConfigureTests(unittest.TestCase):
    def test_enabled_only_late_resolution_idempotence_and_disable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            projects = [root / 'Enabled project', root / 'Disabled project']
            for index, project in enumerate(projects):
                project.mkdir()
                (project / 'project.json').write_text('{"project_name":"Project' + str(index) + '"}')
            disabled_shader = projects[1] / 'ShaderLib/viewsrg.srgi'
            disabled_shader.parent.mkdir()
            disabled_shader.write_bytes(b'// unrelated user-owned file\n')
            original = (disabled_shader.read_bytes(), disabled_shader.stat().st_mtime_ns)
            source = root / 'Source'
            source.mkdir()
            cmake_file = source / 'CMakeLists.txt'
            base = '''cmake_minimum_required(VERSION 3.22)
project(StandaloneSetupIsolation NONE)
function(o3de_gem_setup)
endfunction()
function(ly_add_target)
endfunction()
function(ly_create_alias)
endfunction()
function(o3de_add_variant_dependencies_for_gem_dependencies)
endfunction()
set(PAL_TRAIT_BUILD_HOST_TOOLS TRUE)
set(PAL_TRAIT_MONOLITHIC_DRIVEN_MODULE_TYPE MODULE)
set(LY_PYTHON_CMD "''' + pathlib.Path(sys.executable).as_posix() + '''")
set(LY_PROJECTS "''' + ';'.join(p.as_posix() for p in projects) + '''")
add_subdirectory("''' + GEM.as_posix() + '''" Gem)
# Mimic O3DE resolving project enablement AFTER traversing the Gem directory.
set_property(GLOBAL PROPERTY LY_DELAYED_ENABLE_GEMS_"Project0" SceneColorView)
set_property(GLOBAL PROPERTY LY_DELAYED_ENABLE_GEMS_"Project1" Atom)
'''
            def configure(text):
                cmake_file.write_text(text)
                result = subprocess.run(['cmake', '-S', str(source), '-B', str(root / 'Build')],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            configure(base)
            enabled_shader = projects[0] / 'ShaderLib/viewsrg.srgi'
            self.assertIn('m_sceneColorViewImage', enabled_shader.read_text())
            enabled_before = (enabled_shader.read_bytes(), enabled_shader.stat().st_mtime_ns)
            configure(base)
            self.assertEqual(enabled_before, (enabled_shader.read_bytes(), enabled_shader.stat().st_mtime_ns))
            self.assertEqual(original, (disabled_shader.read_bytes(), disabled_shader.stat().st_mtime_ns))
            self.assertEqual(list(projects[0].rglob('*.bak')), [])
            configure(base.replace('"Project0" SceneColorView', '"Project0" Atom'))
            self.assertEqual(enabled_before, (enabled_shader.read_bytes(), enabled_shader.stat().st_mtime_ns))
            self.assertEqual(original, (disabled_shader.read_bytes(), disabled_shader.stat().st_mtime_ns))

    def test_registered_only_does_not_create_project_shaderlib(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / 'project.json').write_text('{"project_name":"RegisteredOnly"}')
            (root / 'CMakeLists.txt').write_text('''cmake_minimum_required(VERSION 3.22)
project(RegisteredOnly NONE)
# No enabled project list and no Python: merely include the registration hook.
include("''' + (GEM / 'cmake/IntegrateViewSrg.cmake').as_posix() + '''")
set_property(GLOBAL PROPERTY LY_DELAYED_ENABLE_GEMS_"__NOPROJECT__" SceneColorView)
''')
            result = subprocess.run(['cmake', '-S', str(root), '-B', str(root / 'Build')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse((root / 'ShaderLib').exists())


if __name__ == '__main__':
    unittest.main()
