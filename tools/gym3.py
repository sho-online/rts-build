#!/usr/bin/env python3
"""GymFit: تثبيت 1.0.1 ثم 1.0.2 فوقه، درج التطبيقات، شاشة التفعيل، الأوفلاين."""
import subprocess, time, os, hashlib, re

def sh(cmd, t=180):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
    return (r.stdout or "") + (r.stderr or "")

def shot(name):
    sh(f"adb exec-out screencap -p > {name}.png")
    sz = os.path.getsize(f"{name}.png") if os.path.exists(f"{name}.png") else 0
    print(f"  shot {name} size={sz}")
    return sz

def focus():
    o = sh('adb shell dumpsys window | grep -E "mCurrentFocus"').strip()
    return o.splitlines()[0] if o else "(none)"

def ver():
    return sh("adb shell dumpsys package com.sho.gymfit | grep -E 'versionName|versionCode' | head -2").strip().replace("\n", " | ")

def ui(tag):
    sh(f"adb shell uiautomator dump /sdcard/{tag}.xml >/dev/null 2>&1")
    out = sh(f"adb shell cat /sdcard/{tag}.xml")
    return [m for m in re.findall(r'(?:text|content-desc)="([^"]+)"', out) if m.strip()]

def main():
    pkg = "com.sho.gymfit"
    act = "com.sho.gymfit/.MainActivity"
    print("android:", sh("adb shell getprop ro.build.version.release").strip(), "sdk:", sh("adb shell getprop ro.build.version.sdk").strip())

    print("\n=== 1) install 1.0.1 first")
    print(sh("adb install -r --no-streaming dist/app101.apk"))
    print("  version:", ver())

    print("\n=== 2) install 1.0.2 OVER it (no uninstall)")
    out = sh("adb install -r --no-streaming dist/app.apk")
    print(out)
    print("  version:", ver())
    print("  packages:", sh(f"adb shell pm list packages | grep {pkg}").strip())

    print("\n=== 3) open app -> activation")
    sh("adb logcat -c")
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(9)
    print("  focus:", focus())
    shot("k1_activation")
    print("  crash:", sh("adb logcat -d -b crash | tail -5") or "(empty)")

    print("\n=== 4) app drawer label")
    sh("adb shell input keyevent 3"); time.sleep(3)
    sh("adb shell input swipe 540 2200 540 900 400"); time.sleep(4)
    shot("k2_drawer")
    t = ui("dr2")
    print("  GYM entries:", [x for x in t if "gym" in x.lower() or "جيم" in x])
    print("  focus:", focus())

    print("\n=== 5) offline")
    sh("adb shell input keyevent 3"); time.sleep(1)
    sh("adb shell svc wifi disable"); sh("adb shell svc data disable")
    sh("adb shell settings put global airplane_mode_on 1")
    sh("adb shell am broadcast -a android.intent.action.AIRPLANE_MODE --ez state true")
    time.sleep(4)
    print("  ping:", sh("adb shell ping -c 1 -W 3 8.8.8.8 | tail -1").strip() or "(empty)")
    sh(f"adb shell am force-stop {pkg}"); time.sleep(3)
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(14)
    print("  focus:", focus())
    print("  top:", sh("adb shell dumpsys activity activities | grep -iE 'ResumedActivity' | head -2").strip())
    shot("k3_offline")
    print("  offline texts:", ui("of2")[:15])
    print("  crash after offline:", sh("adb logcat -d -b crash | tail -8") or "(empty)")
    print("  app errors:", sh("adb logcat -d | grep -iE 'AndroidRuntime|FATAL|gymfit' | tail -8") or "(none)")
    sh("adb shell settings put global airplane_mode_on 0")
    sh("adb shell am broadcast -a android.intent.action.AIRPLANE_MODE --ez state false")
    sh("adb shell svc wifi enable"); sh("adb shell svc data enable")
    print("\n=== RESULT done")

main()
