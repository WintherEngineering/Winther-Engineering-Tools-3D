import unittest
import tempfile
import xml.etree.ElementTree as ET
import winther as w


class Tests(unittest.TestCase):
    def test_volume(self):
        for d,b,h in [(20,6.5,10),(10,8,2),(50,4,5)]:
            v = w.check(*w.spacer(d,b,h))
            self.assertAlmostEqual(v/(w.math.pi*(d*d-b*b)*h/4), 1, delta=.0005)

    def test_invalid(self):
        for dims in [(2,2,1),(3,4,1),(5,1,0),(5,-1,1)]:
            with self.assertRaises(ValueError):
                w.spacer(*dims)

    def test_open(self):
        vertices, faces = w.spacer(20,6.5,10)
        with self.assertRaises(ValueError):
            w.check(vertices, faces[:-1])

    def test_exports(self):
        with tempfile.TemporaryDirectory() as folder:
            mesh = w.spacer(20,6.5,10)
            path = w.Path(folder)/'a.3mf'
            w.export(path,*mesh)
            with w.zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                for name in z.namelist():
                    ET.fromstring(z.read(name))
                root = ET.fromstring(z.read('3D/3dmodel.model'))
                vs = [tuple(float(v.get(k)) for k in 'xyz') for v in root.findall('.//{*}vertex')]
                fs = [tuple(int(t.get(k)) for k in ('v1','v2','v3')) for t in root.findall('.//{*}triangle')]
                self.assertEqual((vs,fs), mesh)
            path = path.with_suffix('.stl')
            w.export(path,*mesh)
            data = path.read_bytes()
            self.assertEqual(w.struct.unpack('<I',data[80:84])[0],1024)
            self.assertEqual(len(data),84+1024*50)
            with self.assertRaises(FileExistsError):
                w.export(path,*mesh)

    def test_filament(self):
        g,c = w.filament(10,1.75,1.27,160)
        self.assertAlmostEqual(g,30.55,places=2)
        self.assertAlmostEqual(c,4.89,places=2)

    def test_water(self):
        self.assertAlmostEqual(w.heat(4.18,1),60)
        with self.assertRaises(ValueError):
            w.heat(5,0)
