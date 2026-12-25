#!/usr/bin/env python3
"""GymFit 1.0.2: تثبيت فوق القديم، درج التطبيقات (الاسم بالحرف)، شاشة التفعيل، الأوفلاين."""
import subprocess, time, os, hashlib

def sh(cmd, t=120):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
    return (r.stdout or "") + (r.stderr or "")

def shot(name):
    p = f"{name}.png"
    sh(f"adb exec-out screencap -p > {p}")
    sz = os.path.getsize(p) if os.path.exists(p) else 0
    md = hashlib.md5(open(p,'rb').read()).hexdigest()[:10] if sz else ""
    print(f"  shot {name} size={sz} md5={md}")
    return sz

def focus():
    o = sh('adb shell dumpsys window | grep -E "mCurrentFocus"').strip()
    return o.splitlines()[0] if o else "(none)"

def ui_texts(tag):
    sh(f"adb shell uiautomator dump /sdcard/{tag}.xml >/dev/null 2>&1")
    out = sh(f"adb shell cat /sdcard/{tag}.xml")
    import re
    return [m for m in re.findall(r'(?:text|content-desc)="([^"]+)"', out) if m.strip()]

def main():
    pkg = "com.sho.gymfit"
    print("android:", sh("adb shell getprop ro.build.version.release").strip(), "sdk:", sh("adb shell getprop ro.build.version.sdk").strip())
    print("=== installed version")
    print(sh(f"adb shell dumpsys package {pkg} | grep -iE 'versionName|versionCode|firstInstallTime|lastUpdateTime' | head -6"))
    act = sh(f"adb shell cmd package resolve-activity --brief {pkg}").strip().splitlines()[-1].strip()
    print("launcher activity:", act)

    print("\n=== 1) open the app")
    sh("adb logcat -c")
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(8)
    print("  focus:", focus())
    shot("h1_open")
    print("  crash:", sh("adb logcat -d -b crash | tail -6") or "(empty)")

    print("\n=== 2) app drawer: icon + label")
    sh("adb shell input keyevent 3"); time.sleep(3)
    sh("adb shell input swipe 540 2000 540 600 300"); time.sleep(4)
    shot("h2_drawer")
    texts = ui_texts("dr")
    print("  drawer texts:", [t for t in texts if len(t) < 40][:40])
    gym = [t for t in texts if "gym" in t.lower() or "جيم" in t or "GYM" in t]
    print("  GYM LABEL CANDIDATES:", gym)
    print("\n=== 3) back to app: activation screen")
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(7)
    shot("h3_activation")
    acts = ui_texts("ac")
    print("  activation texts:", acts[:25])

    print("\n=== 4) offline screen version")
    sh("adb shell svc wifi disable"); sh("adb shell svc data disable")
    sh("adb shell settings put global airplane_mode_on 1")
    sh("adb shell am broadcast -a android.intent.action.AIRPLANE_MODE --ez state true")
    time.sleep(4)
    print("  ping:", sh("adb shell ping -c 1 -W 3 8.8.8.8 | tail -1").strip() or "(empty)")
    sh(f"adb shell am force-stop {pkg}"); time.sleep(2)
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(12)
    shot("h4_offline")
    off = ui_texts("of")
    print("  offline texts:", off[:15])
    sh("adb shell settings put global airplane_mode_on 0")
    sh("adb shell am broadcast -a android.intent.action.AIRPLANE_MODE --ez state false")
    sh("adb shell svc wifi enable"); sh("adb shell svc data enable")
    print("\n=== RESULT done")

main()
