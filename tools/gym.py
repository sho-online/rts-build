#!/usr/bin/env python3
"""اختبار تطبيق GymFit على المحاكي: تثبيت/فتح/لانشر/شاشة التفعيل/الرجوع/أوفلاين."""
import subprocess, time, os, sys, hashlib

def sh(cmd, t=120):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
    return (r.stdout or "") + (r.stderr or "")

def shot(name):
    p = f"{name}.png"
    sh(f"adb exec-out screencap -p > {p}")
    sz = os.path.getsize(p) if os.path.exists(p) else 0
    h = ""
    if sz:
        h = hashlib.md5(open(p, "rb").read()).hexdigest()[:10]
    print(f"  shot {name} size={sz} md5={h}")
    return sz, h

def focus():
    out = sh('adb shell dumpsys window | grep -E "mCurrentFocus"').strip()
    return out.splitlines()[0] if out else "(none)"

def main():
    print("=== device"); print(sh("adb shell wm size").strip()); print(sh("adb shell wm density").strip())
    print("android:", sh("adb shell getprop ro.build.version.release").strip(), "sdk:", sh("adb shell getprop ro.build.version.sdk").strip())
    pkgs = [l.split(":")[-1].strip() for l in sh("adb shell pm list packages").splitlines() if "gym" in l.lower()]
    print("packages:", pkgs)
    if not pkgs:
        print("RESULT: FAIL no package installed"); return
    pkg = pkgs[0]
    print("=== package info")
    print(sh(f"adb shell dumpsys package {pkg} | grep -iE 'versionName|versionCode|nonLocalizedLabel|firstInstallTime' | head -6"))
    act = sh(f"adb shell cmd package resolve-activity --brief {pkg}").strip().splitlines()[-1].strip()
    print("launcher activity:", act)

    print("\n=== 1) first launch")
    sh("adb logcat -c")
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(9)
    print("  focus:", focus())
    shot("g1_open")
    print("  crash:", sh("adb logcat -d -b crash | tail -5") or "(empty)")
    print("  app lines:", sh("adb logcat -d | grep -iE 'gymfit|AndroidRuntime' | tail -5") or "(none)")

    print("\n=== 2) launcher icon/name")
    sh("adb shell input keyevent 3"); time.sleep(3)
    shot("g2_launcher")
    print("  focus:", focus())

    print("\n=== 3) open again -> activation screen")
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(7)
    shot("g3_screen")
    print("  focus:", focus())
    print("  view:", sh("adb shell dumpsys activity top | grep -iE 'WebView|Chrome' | head -3") or "(no webview lines)")
    print("  ui:", sh("adb shell uiautomator dump /sdcard/g.xml >/dev/null 2>&1; adb shell cat /sdcard/g.xml | tr '<' '\\n' | grep -oE 'text=\"[^\"]+\"' | head -25"))

    print("\n=== 4) back button inside the app")
    sh("adb shell input keyevent 4"); time.sleep(3)
    f1 = focus(); print("  focus after back#1:", f1); shot("g4_back1")
    sh("adb shell input keyevent 4"); time.sleep(3)
    f2 = focus(); print("  focus after back#2:", f2); shot("g5_back2")

    print("\n=== 5) offline")
    sh("adb shell svc wifi disable"); sh("adb shell svc data disable")
    sh("adb shell settings put global airplane_mode_on 1")
    sh("adb shell am broadcast -a android.intent.action.AIRPLANE_MODE --ez state true")
    time.sleep(4)
    print("  ping:", sh("adb shell ping -c 1 -W 3 8.8.8.8 | tail -2").strip() or "(empty)")
    sh(f"adb shell am force-stop {pkg}"); time.sleep(2)
    print(sh(f"adb shell am start -W -n {act}"))
    time.sleep(12)
    print("  focus:", focus())
    shot("g6_offline")
    print("  offline ui:", sh("adb shell uiautomator dump /sdcard/g2.xml >/dev/null 2>&1; adb shell cat /sdcard/g2.xml | tr '<' '\\n' | grep -oE 'text=\"[^\"]+\"' | head -20"))
    sh("adb shell settings put global airplane_mode_on 0")
    sh("adb shell am broadcast -a android.intent.action.AIRPLANE_MODE --ez state false")
    sh("adb shell svc wifi enable"); sh("adb shell svc data enable")
    print("\n=== RESULT done")

main()
