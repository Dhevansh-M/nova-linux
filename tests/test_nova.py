"""Offline behavioral tests. No actual app, drive, network or APT calls."""
from pathlib import Path
import hashlib
import io
import os
import plistlib
import tempfile
import types
import unittest
from unittest.mock import patch,Mock

ROOT = Path(__file__).resolve().parents[1]
CHROOT = ROOT/"config/includes.chroot"
BIN = CHROOT/"usr/local/bin"


def load(name):
    module = types.ModuleType(name)
    exec(compile((BIN/name).read_bytes(),name,"exec"), module.__dict__)
    return module


u = load("nova-update")
app = load("nova-apps")
installer = load("nova-install")
browser = load("nova-browser")


def make(tag="v0.3", **options):
    record = dict(tag_name=tag,draft=False,prerelease=False,published_at="2026-12-24",assets=[])
    record.update(options)
    return record


def asset(data=b"example", tag="v0.3"):
    name="nova-desktop_"+tag.lstrip("v")+"_all.deb"
    return dict(name=name,state="uploaded",size=len(data),
        browser_download_url=u.WEB+"/download/"+tag+"/"+name,
        digest="sha256:"+hashlib.sha256(data).hexdigest())


class UpdaterTests(unittest.TestCase):
    def test_updater_fallback_trust(self):
        import ssl
        bundle = CHROOT/"usr/local/share/nova-roots.pem"
        context = ssl.create_default_context(cafile=str(bundle))
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
        self.assertGreater(context.cert_store_stats()["x509_ca"],100)

    def test_release_filter(self):
        self.assertEqual(u.newest([make()],"0.2")["tag_name"],"v0.3")
        skip = [make(x) for x in ("v0.1","0.2","v0.2.0","v0.3-beta","latest","v0.3/evil",None)]
        skip += [make("v0.6",draft=True),make("v0.6",prerelease=True),make("v0.4",published_at=None)]
        self.assertIsNone(u.newest(skip,"0.2"))
        self.assertEqual(u.newest([make("v0.10"),make("v0.9.8"),make("v0.3")],"0.2")["tag_name"],"v0.10")
        self.assertEqual(u.newest([make("0.2.1")],"0.2")["tag_name"],"0.2.1")
        with self.assertRaises(ValueError):
            u.newest({"message":"Rate limit"},"0.2")

    def test_in_place_requires_exact_name_origin_size_and_digest(self):
        a=asset()
        self.assertEqual(u.package(make(assets=[a])),a)
        for e in (dict(state="new"),dict(size=0),dict(digest=None),dict(digest="sha256:bad"),
                  dict(name="../evil"),dict(browser_download_url="https://example.org/update.deb")):
            self.assertIsNone(u.package(make(assets=[{**a,**e}])))
        self.assertIsNone(u.package(make("v0.4",assets=[a])))

    def test_download_verification(self):
        for body,valid in [(b"example",True),(b"modified",False),(b"wrong!!",False),(b"short",False)]:
            reply=io.BytesIO(body)
            reply.geturl=lambda:"https://release-assets.githubusercontent.com/example"
            with tempfile.TemporaryDirectory() as temp, patch.object(u,"request",return_value=reply):
                if valid:
                    self.assertEqual(u.download(asset(),Path(temp)).read_bytes(),body)
                else:
                    with self.assertRaises(ValueError):
                        u.download(asset(),Path(temp))

    def test_prompt_later_and_skip(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("sys.modules",{"fcntl":Mock(LOCK_EX=2,LOCK_NB=4)}), \
             patch.object(u,"STATE",Path(temp)), patch.object(u,"LIVE",Path(temp)/"absent"), \
             patch.object(u,"installed",return_value="0.2"), patch.object(u,"fetch",return_value=make()) as fetch, \
             patch.object(u,"dialog",return_value=Mock(returncode=1,stdout="Skip this version\n")) as ask, \
             patch.object(u.subprocess,"Popen") as start, patch.object(u.time,"time",return_value=100000) as clock:
            u.check(True)
            self.assertIn("v0.3",ask.call_args.args[1])
            u.check(True)
            self.assertEqual(fetch.call_count,1)
            clock.return_value += u.DAY+1
            u.check(True)
            self.assertEqual(ask.call_count,1)
            fetch.return_value=make("v0.4")
            clock.return_value += u.DAY+1
            u.check(True)
            self.assertEqual(ask.call_count,2)
            start.assert_not_called()
            (Path(temp)/"absent").mkdir()
            u.check(True)
            self.assertEqual(fetch.call_count,3)

    def test_only_activate_on_consent(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("sys.modules",{"fcntl":Mock(LOCK_EX=2,LOCK_NB=4)}), \
             patch.object(u,"STATE",Path(temp)), patch.object(u,"LIVE",Path(temp)/"absent"), \
             patch.object(u,"installed",return_value="0.2"),patch.object(u,"fetch",return_value=make(assets=[asset()])), \
             patch.object(u,"dialog",return_value=Mock(returncode=1,stdout="")) as ask,patch.object(u.subprocess,"Popen") as start:
            u.check(False)
            start.assert_not_called()
            ask.return_value=Mock(returncode=0,stdout="")
            u.check(False)
            start.assert_called_once_with(["kgx","--","/usr/local/bin/nova-update","--install","v0.3",asset()["digest"]])

    def test_updater_in_autostart(self):
        self.assertIn("nova-update-watch",(CHROOT/"etc/xdg/autostart/nova-update.desktop").read_text())
        self.assertIn("nova-update --auto",(BIN/"nova-update-watch").read_text())
        self.assertIn("nova-update",(CHROOT/"usr/share/applications/nova-update.desktop").read_text())


class AppTests(unittest.TestCase):
    def test_windows_apk_arguments(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,{"WAYLAND_DISPLAY":"wayland-0"}), \
                patch.object(app,"runtime",side_effect=lambda k:app.RUNTIMES[k][1]):
            for key,suffix,argv in [("windows",".EXE",["wine"]),("windows",".msi",["wine","msiexec","/i"]),
                                    ("android",".apk",["waydroid","app","install"])]:
                p=Path(tmp)/("test & name"+suffix)
                p.touch()
                self.assertEqual(app.launch_args(key,p),[*argv,str(p)])
            with self.assertRaises(ValueError):
                app.launch_args("windows",p)
            with patch.dict(os.environ,{"WAYLAND_DISPLAY":""}),self.assertRaises(ValueError):
                app.launch_args("android",p)

    def test_mac(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(app,"runtime",return_value="darling"):
            p=Path(tmp)/"My App.app"
            exe=p/"Contents/MacOS/My App"
            exe.parent.mkdir(parents=True)
            exe.touch()
            info=p/"Contents/Info.plist"
            info.write_bytes(plistlib.dumps({"CFBundleExecutable":"My App"}))
            self.assertEqual(app.launch_args("mac",p),["darling",str(exe.resolve())])
            info.write_bytes(plistlib.dumps({"CFBundleExecutable":"../bad"}))
            with self.assertRaises(ValueError):
                app.launch_args("mac",p)

    def test_live_drive_and_iso(self):
        disk={"type":"disk","path":"/dev/sda","size":320072933376,"fstype":"iso9660"}
        self.assertIn("signature",installer.report([disk]))
        disk["children"]=[{"mountpoints":["/run/live/medium"]}]
        self.assertIn("Leave this drive alone",installer.report([disk]))
        disk["fstype"]="ext4"
        disk["children"]=[{"mountpoints":["/media/user/Data"]}]
        self.assertIn("In use",installer.report([disk]))
        disk["children"]=[]
        self.assertIn("Available",installer.report([disk]))
        disk["ro"]=True
        self.assertIn("Read-only",installer.report([disk]))
        self.assertIn("No physical",installer.report([]))

    def test_browser_default_and_rollback(self):
        gio=Mock()
        new=Mock()
        browser.set_default(new,gio)
        self.assertEqual(new.set_as_default_for_type.call_count,4)
        self.assertIn("x-scheme-handler/https",browser.ASSOCIATIONS)
        new.set_as_default_for_type.side_effect=[True,False]
        with self.assertRaises(RuntimeError):
            browser.set_default(new,gio)
        gio.AppInfo.get_default_for_type.return_value.set_as_default_for_type.assert_called_once_with("x-scheme-handler/http")

    def test_debian_sources(self):
        sources = (CHROOT / "etc/apt/sources.list").read_text()
        template = (CHROOT / "usr/local/share/nova-debian-sources.list").read_text()
        self.assertEqual(sources, template)
        for suite in ("trixie", "trixie-updates", "trixie-security"):
            self.assertIn(suite + " main", sources)
        self.assertNotIn("cdrom:", sources)
        self.assertIn("http://security.debian.org/debian-security", sources)

    def test_scripts(self):
        for path in BIN.iterdir():
            if path.is_file() and b"python" in path.read_bytes().splitlines()[0]:
                compile(path.read_bytes(),str(path),"exec")
        for css in CHROOT.rglob("*.css"):
            raw=css.read_text(encoding="utf-8")
            self.assertEqual(raw.count("{"),raw.count("}"),css)


if __name__=="__main__":
    unittest.main()
