#!/usr/bin/env python3
"""GymFit 1.0.3: مسح كاش اللانشر، تثبيت نظيف، صورة الدرج كامل + حدود الأيقونة + فحص themed icons."""
import subprocess, time, os, re

def sh(cmd, t=180):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
    return (r.stdout or "") + (r.stderr or "")

def shot(name):
    sh(f"adb exec-out screencap -p > {name}.png")
    sz = os.path.getsize(f"{name}.png") if os.path.exists(f"{name}.png") else 0
    print(f"  shot {name} size={sz}")
    return sz

def ui(tag):
    sh(f"adb shell uiautomator dump /sdcard/{tag}.xml >/dev/null 2>&1")
    return sh(f"adb shell cat /sdcard/{tag}.xml")

def main():
    pkg = "com.sho.gymfit"
    print("android:", sh("adb shell getprop ro.build.version.release").strip(),
          "sdk:", sh("adb shell getprop ro.build.version.sdk").strip())
    print("launchers:", sh("adb shell cmd package resolve-activity -c android.intent.category.HOME 2>/dev/null | grep -i packageName").strip())

    print("\n=== 1) uninstall old + wipe launcher cache")
    print(" uninstall:", sh(f"adb uninstall {pkg}").strip())
    print(" pm clear gymfit:", sh(f"adb shell pm clear {pkg}").strip())
    for L in ["com.google.android.apps.nexuslauncher", "com.android.launcher3"]:
        print(f" force-stop {L}:", sh(f"adb shell am force-stop {L}").strip())
        print(f" pm clear {L}:", sh(f"adb shell pm clear {L}").strip())
    sh("adb shell rm -rf /data/data/com.google.android.apps.nexuslauncher/cache")
    time.sleep(2)

    print("\n=== 2) install 1.0.3 clean")
    print(sh("adb install --no-streaming dist/app.apk"))
    print("  version:", sh(f"adb shell dumpsys package {pkg} | grep -E 'versionName|versionCode' | head -2").strip().replace("\n"," | "))

    print("\n=== 3) themed icons state")
    for c in ["settings get secure themed_icon_state",
              "settings get secure icon_blacklist",
              "settings get system themed_icon_state",
              "cmd overlay list | grep -i -E 'themed|monochrome' | head -5",
              "settings list secure | grep -i -E 'themed|icon' | head -10"]:
        print(f"  $ {c}\n    ->", sh("adb shell " + c).strip().replace("\n", " ; ") or "(empty)")

    print("\n=== 4) home + drawer")
    sh("adb shell input keyevent 3"); time.sleep(4)
    shot("g0_home")
    sh("adb shell input swipe 540 2100 540 700 350"); time.sleep(5)
    shot("g1_drawer")
    xml = ui("dr4")
    m = re.search(r'content-desc="GYM FIT"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        m = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*content-desc="GYM FIT"', xml)
    if m:
        print("  ICON_BOUNDS", m.group(1), m.group(2), m.group(3), m.group(4))
    else:
        print("  ICON_BOUNDS (not found)")
    texts = [x for x in re.findall(r'(?:text|content-desc)="([^"]+)"', xml) if x.strip()]
    print("  drawer texts sample:", texts[:25])
    print("  GYM entries:", [x for x in texts if "gym" in x.lower()])
    print("\n=== RESULT done")

main()
