from pathlib import Path
from urllib.request import urlopen

settings = Path("android/app/src/main/java/com/dd3boh/outertune/ui/screens/settings/SettingsScreen.kt")
source = settings.read_text(encoding="utf-8")

imports = [
    ("import androidx.compose.foundation.layout.Spacer\n", "import androidx.compose.foundation.Image\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.material3.ExperimentalMaterial3Api\n", "import androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.ExperimentalMaterial3Api\n"),
    ("import androidx.compose.ui.res.stringResource\n", "import androidx.compose.ui.res.painterResource\nimport androidx.compose.ui.res.stringResource\n"),
    ("import androidx.compose.material3.Text\n", "import androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\n"),
]
for old, new in imports:
    if new not in source:
        if old not in source:
            raise SystemExit(f"Cannot locate import anchor: {old.strip()}")
        source = source.replace(old, new, 1)

needle = """    SettingsContentPane(
        modifier = Modifier.fillMaxHeight(),"""
replacement = """    var showDonationDialog by rememberSaveable { mutableStateOf(false) }

    if (showDonationDialog) {
        AlertDialog(
            onDismissRequest = { showDonationDialog = false },
            title = { Text("赞赏支持") },
            text = {
                Column {
                    Image(
                        painter = painterResource(R.drawable.reward_code),
                        contentDescription = "华明辉赞赏码",
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Text("感谢支持尤湖沿音乐的持续开发。")
                }
            },
            confirmButton = {
                TextButton(onClick = { showDonationDialog = false }) {
                    Text("关闭")
                }
            },
        )
    }

    SettingsContentPane(
        modifier = Modifier.fillMaxHeight(),"""
if "var showDonationDialog by rememberSaveable" not in source:
    if needle not in source:
        raise SystemExit("Cannot locate SettingsContentPane insertion point")
    source = source.replace(needle, replacement, 1)

needle2 = """        SaltGroupedCard(
            modifier = Modifier.fillMaxWidth()
        ) {
            val hasCrash = remember { AppLogManager.hasCrashLog() }"""
replacement2 = """        SaltGroupedCard(
            modifier = Modifier.fillMaxWidth()
        ) {
            SettingsNavPreference(
                title = { Text("赞赏支持") },
                description = "支持尤湖沿音乐持续开发",
                icon = { Icon(Icons.Rounded.Info, null) },
                onClick = { showDonationDialog = true },
            )
            val hasCrash = remember { AppLogManager.hasCrashLog() }"""
if 'title = { Text("赞赏支持") }' not in source:
    if needle2 not in source:
        raise SystemExit("Cannot locate support group insertion point")
    source = source.replace(needle2, replacement2, 1)

settings.write_text(source, encoding="utf-8")
asset = Path("android/app/src/main/res/drawable-nodpi/reward_code.png")
asset.parent.mkdir(parents=True, exist_ok=True)
url = "https://raw.githubusercontent.com/huqingci1234/hmh-share/main/reward.png"
with urlopen(url, timeout=30) as response:
    data = response.read()
if not data.startswith(b"\x89PNG\r\n\x1a\n"):
    raise SystemExit("Downloaded reward image is not a PNG")
asset.write_bytes(data)
print("Applied: settings entry, in-app reward dialog, original reward image.")

# Give the Android app its confirmed Youhuyan application ID. Keep the upstream
# Kotlin namespace intact so source/resource package paths remain stable.
gradle_file = Path("android/app/build.gradle.kts")
gradle_source = gradle_file.read_text(encoding="utf-8")
old_application_id = 'applicationId = "com.dd3boh.outertune"'
new_application_id = 'applicationId = "com.youhuyan.music"'
if new_application_id not in gradle_source:
    if old_application_id not in gradle_source:
        raise SystemExit("Cannot locate upstream applicationId; refusing to guess")
    gradle_source = gradle_source.replace(old_application_id, new_application_id, 1)
    gradle_file.write_text(gradle_source, encoding="utf-8")
print("Applied: Android applicationId com.youhuyan.music.")


# Replace the upstream launcher label with the confirmed Youhuyan product name.
for label_file in (
    Path("android/app/src/main/res/values/app_name.xml"),
    Path("android/app/src/debug/res/values/app_name.xml"),
):
    if label_file.exists():
        label_source = label_file.read_text(encoding="utf-8")
        if "<string name=\"app_name\">" not in label_source:
            raise SystemExit(f"Cannot locate app_name in {label_file}")
        import re
        label_source, count = re.subn(
            r'(<string name="app_name">).*?(</string>)',
            r'\\1尤湖沿音乐\\2',
            label_source,
            count=1,
        )
        if count != 1:
            raise SystemExit(f"Failed to update app label in {label_file}")
        label_file.write_text(label_source, encoding="utf-8")
print("Applied: launcher name 尤湖沿音乐.")
