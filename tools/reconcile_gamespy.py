"""Reconcile the pinned GameSpy patch with a partially Android-ready submodule.
Only the local checkout is modified. Preserve upstream notices and fail closed
when the existing threading implementation does not match the reviewed form.
"""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / ".upstream-work/android"
SUB = ENGINE / "Externals/GameSpy"
REL = "src/GameSpy/common/linux/gsThreadLinux.c"
PATCH = ENGINE / "misc/android/patches/gamespy-android-threading.patch"

def git(*args, check=True):
    return subprocess.run(["git", "-C", str(SUB), *map(str, args)],
                          capture_output=True, check=check)

def reconcile():
    if git("apply", "--check", PATCH, check=False).returncode == 0:
        print("Original GameSpy patch applies cleanly")
        return
    if git("apply", "--reverse", "--check", PATCH, check=False).returncode == 0:
        print("GameSpy patch already applied")
        return

    target = SUB / REL
    source = target.read_text(encoding="utf-8")
    base = git("show", "HEAD:" + REL).stdout.decode("utf-8").replace("\r\n", "\n")
    if source != base:
        raise RuntimeError("Unexpected local GameSpy modifications; refusing to overwrite")

    # The pinned GameSpy tree can already implement the Android join/detach
    # behavior under different comments/formatting. Check the actual functions.
    cancel = source.split("void gsiCancelThread(GSIThreadID id)", 1)[1].split("void gsiExitThread", 1)[0]
    exit_thread = source.split("void gsiExitThread(GSIThreadID id)", 1)[1].split("void gsiCleanupThread", 1)[0]
    cleanup = source.split("void gsiCleanupThread(GSIThreadID id)", 1)[1].split("gsi_u32 gsiHasThreadShutdown", 1)[0]
    if not all((
        "#if defined(__ANDROID__)" in cancel,
        "pthread_join(id.thread, NULL)" in cancel,
        "#else" in cancel and cancel.index("#else") < cancel.index("pthread_cancel(id.thread)"),
        "#if !defined(__ANDROID__)" in exit_thread,
        "pthread_detach(id.thread)" in exit_thread,
        "#if defined(__ANDROID__)" in cleanup,
        "pthread_join(id.thread, NULL)" in cleanup,
    )):
        raise RuntimeError("GameSpy Android threading differs from reviewed source")
    anchor = "\tpthread_attr_init(&id->attr);\n\tpthread_attr_setstacksize(&id->attr, theStackSize);"
    if source.count(anchor) != 1:
        raise RuntimeError("GameSpy stack initialization anchor mismatch")
    if "PTHREAD_STACK_MIN" in source:
        raise RuntimeError("Unexpected existing stack minimum adjustment")
    updated = source.replace(anchor, """#if defined(__ANDROID__)
    if (theStackSize < PTHREAD_STACK_MIN)
        theStackSize = PTHREAD_STACK_MIN;
#endif
""" + anchor, 1)
    target.write_text(updated, encoding="utf-8", newline="\n")
    try:
        # Regenerate only the local patch against the actual pinned base. The
        # upstream script will recognize this as already applied, not skip it.
        diff = git("diff", "--no-ext-diff", "--no-color", "--", REL).stdout
        if not diff:
            raise RuntimeError("No GameSpy patch generated")
        temp = PATCH.with_suffix(".reconciled.patch")
        temp.write_bytes(diff)
        try:
            git("apply", "--reverse", "--check", temp)
            temp.replace(PATCH)
        finally:
            if temp.exists():
                temp.unlink()
    except Exception:
        target.write_text(source, encoding="utf-8", newline="\n")
        raise
    print("Reconciled GameSpy Android patch against pinned submodule")

if __name__ == "__main__":
    reconcile()
