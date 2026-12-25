#!/usr/bin/env python3
"""Rebrands Metrolist v14 into hu4a1ra for iOS. Usage: rebrand_ios.py <metrolist_src_dir> <own_repo_dir>"""
import shutil
import sys
from pathlib import Path

src = Path(sys.argv[1])
own = Path(sys.argv[2])


def replace_once(old_text, new_text):
    def fn(s):
        if s.count(old_text) != 1:
            sys.exit(f"REBRAND FAILED: expected exactly one match of: {old_text[:60]}")
        return s.replace(old_text, new_text)
    return fn


def edit(path, fn, label):
    p = src / path
    old = p.read_text(encoding="utf-8")
    new = fn(old)
    if new == old:
        sys.exit(f"REBRAND FAILED: nothing changed for {label} ({path})")
    p.write_text(new, encoding="utf-8")
    print(f"ok: {label}")


# 1. Visible English strings (credits and links are handled separately)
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


# 2. About screen: one creator card, no collaborators, no coffee/GitHub/website buttons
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

# 3. iPhone home screen name. Keep bundle ID, app group and URL schemes unchanged.
def product_name(s):
    return replace_once("PRODUCT_NAME = Metrolist", "PRODUCT_NAME = hu4a1ra")(s)

edit("iosApp/Configuration/Config.xcconfig", product_name, "iPhone app name")

def display_name(s):
    return replace_once("<string>Metrolist</string>", "<string>hu4a1ra</string>")(s)

edit("iosApp/Configuration/Info.plist", display_name, "iPhone display name")

# 4. App icon: your photo
shutil.copyfile(own / "icon1024.png", src / "iosApp/Assets.xcassets/AppIcon.appiconset/AppIcon.png")
print("ok: iPhone icon")
print("REBRAND DONE")
