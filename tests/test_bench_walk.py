import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.bench_walk import check_client, preset_args, read_capture


class WalkBench(unittest.TestCase):
    def test_settings_from_launcher(self):
        line = ('/Game/GDUT/Campus#Gate -ResX=2560 -ResY=1440 -fullscreen '
                '-ExecCmds="sg.ShadowQuality 3,r.ScreenPercentage 100,'
                'r.Shadow.Virtual.ResolutionLodBiasDirectional -1.5,r.VSync 0,t.MaxFPS 0"')
        self.assertEqual(preset_args(line)['r.ScreenPercentage'], '100')
        for change in ['t.MaxFPS 60', 't.MaxFPS 0,quit', 't.MaxFPS 0,r.VSync 1']:
            with self.assertRaises(ValueError):
                preset_args(line.replace('t.MaxFPS 0', change))

    def test_confirmed_positions_and_actual_settings(self):
        settings = {'r.ScreenPercentage': '100', 'r.Test': '1'}
        log = ('[date][  0]r.ScreenPercentage = "100"\n[date][  0]r.Test = "true"\n'
               'FirstPersonCharacter_C_42.CollisionCylinder.RelativeLocation = (X=8,Y=1,Z=-0.25)\n'
               'PlayerStart_1.CollisionCapsule.RelativeLocation = (X=1,Y=0,Z=0)\n'
               'FirstPersonCharacter_C_42.CollisionCylinder.RelativeLocation = (X=4,Y=2,Z=0)\n')
        self.assertEqual(check_client(log, settings), [[8, 1, -.25], [4, 2, 0]])
        with self.assertRaises(ValueError):
            check_client(log, {'r.ScreenPercentage': '85'})
        with self.assertRaises(ValueError):
            check_client(log.split('PlayerStart')[0], settings)

    def test_capture(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'Profile.csv'
            # UE appends GPU scopes during recording. Account for earlier
            # frames where a later scope was absent and keep the long frame.
            header = 'EVENTS,FrameTime,GPUTime,GameThreadTime,RenderThreadTime'
            path.write_text('\n'.join([
                header, ',400,20,18,21', ',10,9,2,9',
                '"event, second",10,8,1,8,3', ',40,13,1,10,6',
                header + ',GPU/LumenReflections',
                '[HasHeaderRowAtEnd],1,[systemresolution.resx],2560,'
                '[systemresolution.resy],1440,[gpu],test,[commandline],hidden',
            ]), encoding='utf-8-sig')
            result = read_capture(path, 4, 1)
            self.assertEqual(result['resolution'], [2560, 1440])
            self.assertEqual(result['samples'], 3)
            self.assertEqual(result['fps'], 50)
            self.assertEqual(result['timings_ms']['FrameTime']['p95'], 40)
            self.assertEqual(result['gpu_scopes_ms']['LumenReflections'], 3)
            self.assertEqual(result['over_33ms'], 1)
            self.assertNotIn('hidden', json.dumps(result))
            with self.assertRaises(ValueError):
                read_capture(path, 6, 1)
            with self.assertRaises(ValueError):
                read_capture(path, 4, 4)
