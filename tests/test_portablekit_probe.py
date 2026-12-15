"""Synthetic refusal and isolation checks for the optional upstream comparison."""
import json
import hashlib
import os
import struct
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from test_elf import ROOT, fixture
from elf import ValidationError
from portablekit_probe import aot_execution_counters, checked_input_plan, checked_source, clear_packet, main, probe_environment, summarize_bmp, validate_media


class PortableKitProbeTests(unittest.TestCase):
    def test_native_aot_counter_requires_one_consistent_admission(self):
        trace = ('Exact input admitted; headless hybrid diagnostic entry_aot_linked=1\n'
                 'native_aot_entry_calls=1 interpreter_instructions=100\n')
        self.assertEqual(aot_execution_counters(trace), {
            'entry_linked': True, 'native_entry_calls': 1, 'interpreter_instructions': 100})
        for invalid in (trace + trace, trace.replace('entry_aot_linked=1', 'entry_aot_linked=0'),
                        trace.replace('native_aot_entry_calls=1', 'native_aot_entry_calls=-1'),
                        trace.replace('interpreter_instructions=100', 'interpreter_instructions=x')):
            with self.subTest(invalid=invalid[:80]), self.assertRaises(ValueError):
                aot_execution_counters(invalid)
        with self.assertRaisesRegex(ValueError, 'exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--require-aot'])

    def test_hot_aot_counter_is_distinct_and_required_explicitly(self):
        trace = ('Exact input admitted; Vulkan hybrid diagnostic entry_aot_linked=1\n'
                 'native_aot_entry_calls=1 interpreter_instructions=100\n'
                 'native_hot_aot_calls=37\n')
        self.assertEqual(aot_execution_counters(trace)['native_hot_calls'], 37)
        with self.assertRaisesRegex(ValueError, 'at most one'):
            aot_execution_counters(trace + 'native_hot_aot_calls=1\n')
        with self.assertRaisesRegex(ValueError, 'also needs'):
            main(['render-game', 'local/game/EBOOT.BIN', '--iso', 'local/unused.iso',
                  '--require-hot-aot'])

    def test_host_crash_never_becomes_verified_aot_execution(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            output = Path(directory) / 'run'
            def crashed(_command, log, _validation_deadline, **_kwargs):
                log.write('Exact input admitted; Vulkan hybrid diagnostic entry_aot_linked=1\n'
                          'native_aot_entry_calls=1 interpreter_instructions=4373100004\n'
                          'native_hot_aot_calls=108\n'
                          'stop=Dispatch limit reached at 0x0885FBD8\n')
                return 0xC0000005, None
            with patch('portablekit_probe.validate'), patch(
                    'portablekit_probe.validate_media', return_value='a' * 64), patch(
                    'portablekit_probe.checked_source', return_value='b' * 40), patch(
                    'portablekit_probe.run_mounted', side_effect=crashed):
                self.assertEqual(main(['render-game', 'local/unused.elf', '--iso', 'local/unused.iso',
                                       '--output', str(output), '--require-aot', '--require-hot-aot']), 1)
            report = json.loads((output / 'execution.json').read_text())
            self.assertEqual(report['status'], 'host_access_violation')
            self.assertEqual(report['execution']['native_hot_calls'], 108)
            self.assertTrue(report['scope'].startswith('UNVERIFIED'))

    def test_wrong_input_has_no_side_effects(self):
        (ROOT / 'local').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            elf = Path(directory) / 'synthetic.elf'
            elf.write_bytes(fixture())
            output = Path(directory) / 'output'
            with patch('portablekit_probe.checked_source') as source, patch('subprocess.run') as run:
                with self.assertRaises(ValidationError):
                    main(['run', str(elf), '--output', str(output)])
                source.assert_not_called()
                run.assert_not_called()
                self.assertFalse(output.exists())

    def test_unpinned_or_modified_reference_is_refused(self):
        pin = json.loads((ROOT / 'dependencies.json').read_text())['portablekit']['revision']
        for revision, dirty in [('0' * 40, ''), (pin, ' M host/system.cpp'),
                                (pin, '?? host/unknown.cpp')]:
            with patch('subprocess.check_output', side_effect=[revision, dirty]), self.assertRaises(ValueError):
                checked_source(Path('unused'))
        with patch('subprocess.check_output', side_effect=[pin, '']):
            self.assertEqual(checked_source(Path('unused')), pin)

    def test_environment_drops_inherited_runtime_overrides(self):
        with patch.dict(os.environ, {'PSPRECOMP_MAX_DISPATCHES': '0', 'psprecomp_no_interpreter': '1',
                                     'AZAZEL6_EVAL_FAST_LOADING': '1', 'AZAZEL6_EVAL_DATA_DIR': 'outside',
                                     'AZAZEL6_EVAL_TRACE_MPEG': '1'}, clear=True):
            env = probe_environment(Path('local/probe'))
            traced = probe_environment(Path('local/probe'), trace_mpeg=True)
        self.assertNotIn('PSPRECOMP_MAX_DISPATCHES', env)
        self.assertNotIn('psprecomp_no_interpreter', env)
        self.assertEqual(env['AZAZEL6_EVAL_FAST_LOADING'], '0')
        self.assertEqual(env['AZAZEL6_EVAL_STRICT_HLE'], '1')
        self.assertEqual(env['AZAZEL6_EVAL_DATA_DIR'], str(Path('local/probe')))
        self.assertEqual(env['AZAZEL6_EVAL_LIST_STUBS'], '1')
        self.assertNotIn('AZAZEL6_EVAL_TRACE_MPEG', env)
        self.assertEqual(traced['AZAZEL6_EVAL_TRACE_MPEG'], '1')
        with self.assertRaisesRegex(ValueError, 'bounded exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--trace-mpeg'])
        with self.assertRaisesRegex(ValueError, 'bounded exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--capture-every', '600'])
        with self.assertRaisesRegex(ValueError, 'bounded exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--live-input'])
        with self.assertRaisesRegex(ValueError, 'bounded exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--input-plan', 'local/unused.txt'])
        with self.assertRaisesRegex(ValueError, 'bounded exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--press-start-frame', '6000'])
        with self.assertRaisesRegex(ValueError, 'bounded exact-ISO'):
            main(['run', 'local/game/EBOOT.BIN', '--press-cross-frame', '600'])
        with self.assertRaisesRegex(ValueError, 'bounded virtual button press'):
            main(['render-game', 'local/game/EBOOT.BIN', '--iso', 'local/unused.iso',
                  '--hold-frames', '120'])
        with self.assertRaisesRegex(ValueError, 'first Start'):
            main(['render-game', 'local/game/EBOOT.BIN', '--iso', 'local/unused.iso',
                  '--press-second-start-frame', '960'])

    def test_private_input_plan_is_bounded_and_explicit(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            path = Path(directory) / 'plan.txt'
            path.write_text('600 start\n960 start\n1500 a\n1800 dpdown\n')
            self.assertEqual(checked_input_plan(path),
                             '600:pad start 4;960:pad start 4;1500:pad a 4;1800:pad dpdown 4')
            for invalid in ('600 start\n600 a\n', '600 start\n599 a\n',
                            '600 start 120\n', '31000 start\n', '600 quit\n', ''):
                with self.subTest(invalid=invalid):
                    path.write_text(invalid)
                    with self.assertRaises(ValueError):
                        checked_input_plan(path)

    def test_media_preflight_refuses_size_hash_and_deadline(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            path = Path(directory) / 'disc.iso'
            path.write_bytes(b'fake disc')
            profile = {'media': {'size': 9, 'sha256': hashlib.sha256(b'fake disc').hexdigest()}}
            self.assertEqual(validate_media(path, profile, float('inf')), profile['media']['sha256'])
            with self.assertRaisesRegex(ValueError, 'size'):
                validate_media(path, {'media': {**profile['media'], 'size': 10}}, float('inf'))
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                validate_media(path, {'media': {**profile['media'], 'sha256': '0' * 64}}, float('inf'))
            with self.assertRaisesRegex(ValueError, 'timed out'):
                validate_media(path, profile, 0)

    def test_renderer_capture_requires_bounded_bmp(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            path = Path(directory) / 'game.bmp'
            header = bytearray(54)
            header[:2] = b'BM'
            struct.pack_into('<I', header, 2, 62)
            struct.pack_into('<I', header, 10, 54)
            struct.pack_into('<IiiHHI', header, 14, 40, 2, 1, 1, 24, 0)
            path.write_bytes(header + b'\0\0\0\xff\0\0\0\0')
            self.assertEqual(summarize_bmp(path)['nonblack_pixels'], 1)
            path.write_bytes(header + b'\0\0\0')
            self.assertEqual(summarize_bmp(path)['status'], 'invalid')
            with self.assertRaisesRegex(ValueError, 'exact ISO'):
                main(['render-game', 'local/game/EBOOT.BIN', '--output', str(Path(directory) / 'out')])

    def test_wrong_media_has_no_output_or_child(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            output = Path(directory) / 'output'
            disc = Path(directory) / 'wrong.iso'
            disc.write_bytes(b'wrong')
            with patch('portablekit_probe.validate') as executable, patch('portablekit_probe.checked_source') as source, patch(
                    'subprocess.Popen') as child:
                with self.assertRaisesRegex(ValueError, 'ISO size'):
                    main(['run', 'local/game/EBOOT.BIN', '--iso', str(disc), '--output', str(output)])
                executable.assert_called_once()
                source.assert_not_called()
                child.assert_not_called()
                self.assertFalse(output.exists())

    def test_clear_packet_is_complete_and_owned(self):
        sha = "a" * 64
        trace = f"input_sha256={sha}\nge_list=2 begin=0x08004000 end=0x08004100 pc=0x08004000 commands=8 status=4\nge_clear_vertices=2 address=0x08004080\n"
        trace += "".join(f"ge_vertex_word=0x{0x08004080 + i * 4:08X} value=0x{i:08X}\n" for i in range(6))
        self.assertEqual(clear_packet(trace, sha), "AZAZEL6_CLEAR_V1 2\n0\n1\n2\n3\n4\n5\n")
        bad = [trace.replace(sha, "b" * 64), trace + f"input_sha256={sha}\n",
               trace.replace("vertices=2", "vertices=3"), trace.replace("vertices=2", "vertices=4294967295"),
               trace.replace("0x08004080", "0x88004080"), trace.replace("end=0x08004100", "end=0x08004084"),
               trace.replace("ge_vertex_word=0x08004084", "ge_vertex_word=0x08004080"),
               trace.rsplit("ge_vertex_word", 1)[0], trace + trace]
        for value in bad:
            with self.subTest(value=value[:80]), self.assertRaises(ValueError):
                clear_packet(value, sha)

    def test_renderer_probe_is_bounded_and_separate_from_game_run(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'local') as directory:
            output = Path(directory) / 'renderer'
            with patch('portablekit_probe.checked_source', return_value='a' * 40), patch(
                    'portablekit_probe.subprocess.run', return_value=SimpleNamespace(returncode=0)) as run:
                self.assertEqual(main(['render-test', '--output', str(output)]), 0)
            command = run.call_args.args[0]
            self.assertEqual(command[1:], ['--test-renderer'])
            self.assertEqual(run.call_args.kwargs['timeout'], 30)
            self.assertNotIn('AZAZEL6_EVAL_NO_RENDER', run.call_args.kwargs['env'])
            report = json.loads((output / 'renderer.json').read_text())
            self.assertEqual(report['status'], 'synthetic_contract_passed')
            self.assertIn('no game execution', report['scope'])
