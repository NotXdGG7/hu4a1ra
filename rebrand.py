#!/usr/bin/env python3
"""Rebrands Metrolist v14 into hu4a1ra. Usage: rebrand.py <metrolist_src_dir> <own_repo_dir>"""
import re
import shutil
import sys
from pathlib import Path

src = Path(sys.argv[1])
own = Path(sys.argv[2])


def edit(path, fn, label):
    p = src / path
    old = p.read_text(encoding="utf-8")
    new = fn(old)
    if new == old:
        sys.exit(f"REBRAND FAILED: nothing changed for {label} ({path})")
    p.write_text(new, encoding="utf-8")
    print(f"ok: {label}")


def replace_once(old_text, new_text):
    def fn(s):
        if s.count(old_text) != 1:
            sys.exit(f"REBRAND FAILED: expected exactly one match of: {old_text[:60]}")
        return s.replace(old_text, new_text)
    return fn


# 1. App id suffix and launcher label (debug build, signed with the fixed key)
def gradle(s):
    s = replace_once('applicationIdSuffix = ".debug"', 'applicationIdSuffix = ".hu4a1ra"')(s)
    s = replace_once('manifestPlaceholders["appLabel"] = "Metrolist KMP Debug"', 'manifestPlaceholders["appLabel"] = "hu4a1ra"')(s)
    return s


edit("androidApp/build.gradle.kts", gradle, "app id and launcher name")

# 2. Visible English strings: Metrolist -> hu4a1ra (credits and links are handled separately)
def strings(s):
    out = []
    for line in s.split("\n"):
        stripped = line.strip()
        if (
            stripped.startswith("<string ")
            and "Metrolist" in line
            and "http" not in line
            and "github" not in line.lower()
            and 'name="account_menu_license"' not in line
            and 'name="credits_creator"' not in line
            and 'name="credits_license_desc"' not in line
        ):
            line = line.replace("Metrolist", "hu4a1ra")
        out.append(line)
    s = "\n".join(out)
    s = s.replace(
        '<string name="credits_creator">Creator of Metrolist</string>',
        '<string name="credits_creator">Made For Personal Use</string>',
    )
    s = s.replace(
        '<string name="credits_license_desc">Metrolist is licensed under GPL-3.0</string>',
        '<string name="credits_license_desc">Based on Metrolist by Mo Agamy. Licensed under GPL-3.0</string>',
    )
    return s


edit("shared/src/commonMain/composeResources/values/strings.xml", strings, "app strings")

# 3. About screen: one creator card, no collaborators, no coffee/GitHub/website buttons
def about_content(s):
    a = s.index("    val lead: AboutContributor =")
    b = s.index("    val all: List<AboutContributor>")
    block = '''    val lead: AboutContributor =
        AboutContributor(
            name = "Huraira Aness",
            role = AboutContributorRole.CREATOR,
            customAvatarUrl = "https://raw.githubusercontent.com/NotXdGG7/hu4a1ra/main/avatar.jpg",
            avatarShape = AboutAvatarShape.COOKIE_9_SIDED,
            favoriteSongVideoId = "Mh2JWGWvy_Y",
        )

    val leads: List<AboutContributor> = emptyList()

    val collaborators: List<AboutContributor> = emptyList()

'''
    return s[:a] + block + s[b:]


edit("shared/src/commonMain/kotlin/com/metrolist/shared/ui/screens/AboutContent.kt", about_content, "About contributors")


def about_screen(s):
    marker = "    avatarSize: Dp = 48.dp,\n) {\n    Column(Modifier.fillMaxWidth()) {"
    if s.count(marker) != 1:
        sys.exit("REBRAND FAILED: CollaboratorsList signature not found")
    return s.replace(marker, "    avatarSize: Dp = 48.dp,\n) {\n    if (contributors.isEmpty()) return\n    Column(Modifier.fillMaxWidth()) {")


edit("shared/src/commonMain/kotlin/com/metrolist/shared/ui/screens/AboutScreen.kt", about_screen, "hide empty About sections")

# 4. Launcher icon: your photo
res = src / "androidApp/src/main/res"
shutil.copyfile(own / "icon.png", res / "drawable-nodpi" / "ic_launcher_photo.png")
(res / "mipmap-anydpi-v26" / "ic_launcher.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@android:color/black" />\n'
    '    <foreground android:drawable="@drawable/ic_launcher_photo" />\n'
    "</adaptive-icon>\n",
    encoding="utf-8",
)
print("ok: launcher icon")
print("REBRAND DONE")
