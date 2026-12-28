from pathlib import Path
from urllib.request import urlopen

settings = Path("android/app/src/main/java/com/dd3boh/outertune/ui/screens/settings/SettingsScreen.kt")
source = settings.read_text(encoding="utf-8")

imports = [
    ("import androidx.compose.foundation.layout.Spacer\n", "import androidx.compose.foundation.Image\nimport androidx.compose.foundation.layout.aspectRatio\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.rememberScrollState\nimport androidx.compose.foundation.verticalScroll\nimport androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.material3.ExperimentalMaterial3Api\n", "import androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.ExperimentalMaterial3Api\n"),
    ("import androidx.compose.ui.res.stringResource\n", "import androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.res.painterResource\nimport androidx.compose.ui.res.stringResource\n"),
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
            title = { Text("赞助与支持") },
            text = {
                Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
                    Text("华明辉专属赞赏码")
                    Image(
                        painter = painterResource(R.drawable.reward_code),
                        contentDescription = "华明辉赞赏码",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxWidth().aspectRatio(1f),
                    )
                    Text("微信付款码")
                    Image(
                        painter = painterResource(R.drawable.wechat_payment_code),
                        contentDescription = "微信付款码",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxWidth().aspectRatio(1f),
                    )
                    Text("支付宝付款码")
                    Image(
                        painter = painterResource(R.drawable.alipay_payment_code),
                        contentDescription = "支付宝付款码",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxWidth().aspectRatio(1f),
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
asset_dir = Path("android/app/src/main/res/drawable-nodpi")
asset_dir.mkdir(parents=True, exist_ok=True)
assets = {
    "reward_code.png": "https://raw.githubusercontent.com/huqingci1234/youhuyan-appreciation/main/assets/appreciation/reward.png",
    "wechat_payment_code.png": "https://raw.githubusercontent.com/huqingci1234/youhuyan-appreciation/main/assets/appreciation/wechat.png",
    "alipay_payment_code.png": "https://raw.githubusercontent.com/huqingci1234/youhuyan-appreciation/main/assets/appreciation/alipay.png",
}
for filename, url in assets.items():
    with urlopen(url, timeout=30) as response:
        data = response.read()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit(f"Downloaded image is not a PNG: {filename}")
    (asset_dir / filename).write_bytes(data)
print("Applied: settings entry, three original appreciation/payment QR codes.")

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
            r'\1尤湖沿音乐\2',
            label_source,
            count=1,
        )
        if count != 1:
            raise SystemExit(f"Failed to update app label in {label_file}")
        label_file.write_text(label_source, encoding="utf-8")
print("Applied: launcher name 尤湖沿音乐.")


# Keep the updater bound to the Youhuyan repository. The Android directory is
# an upstream submodule, so these changes are applied after checkout on every CI build.
updates_file = Path("android/app/src/main/java/com/dd3boh/outertune/updates/AppRelease.kt")
updates_source = updates_file.read_text(encoding="utf-8")
if 'https://github.com/raclen/AnhePlayer-Mobile' not in updates_source:
    raise SystemExit("Cannot locate upstream project URL")
updates_source = updates_source.replace(
    "https://github.com/raclen/AnhePlayer-Mobile",
    "https://github.com/huqingci1234/youhuyan-music-app",
    1,
)
if "https://api.github.com/repos/raclen/AnhePlayer-Mobile/releases?per_page=30" not in updates_source:
    raise SystemExit("Cannot locate upstream Releases API")
updates_source = updates_source.replace(
    "https://api.github.com/repos/raclen/AnhePlayer-Mobile/releases?per_page=30",
    "https://api.github.com/repos/huqingci1234/youhuyan-music-app/releases?per_page=30",
    1,
)
if "(?:AnhePlayer|OuterTune)-" not in updates_source:
    raise SystemExit("Cannot locate upstream APK asset naming rule")
updates_source = updates_source.replace(
    "(?:AnhePlayer|OuterTune)-",
    "(?:AnhePlayer|OuterTune|YouhuyanMusic)-",
    1,
)
updates_file.write_text(updates_source, encoding="utf-8")
print("Applied: updater reads only huqingci1234/youhuyan-music-app.")

# Keep the fork's Android version one patch ahead of the upstream version.
# This runs on every upstream sync, so it must not pin a one-time version number.
gradle_file = Path("android/app/build.gradle.kts")
gradle_lines = gradle_file.read_text(encoding="utf-8").splitlines()
code_index = next((i for i, line in enumerate(gradle_lines) if line.strip().startswith("versionCode =")), None)
name_index = next((i for i, line in enumerate(gradle_lines) if line.strip().startswith("versionName =")), None)
if code_index is None or name_index is None:
    raise SystemExit("Cannot read upstream Android version metadata")
upstream_code = int(gradle_lines[code_index].split("=", 1)[1].strip())
upstream_name = gradle_lines[name_index].split('"')[1]
parts = upstream_name.split(".")
if len(parts) < 2 or not parts[-1].isdigit():
    raise SystemExit(f"Unsupported upstream versionName: {upstream_name}")
parts[-1] = str(int(parts[-1]) + 1)
youhuyan_name = ".".join(parts)
youhuyan_code = upstream_code + 1
indent_code = gradle_lines[code_index][:len(gradle_lines[code_index]) - len(gradle_lines[code_index].lstrip())]
indent_name = gradle_lines[name_index][:len(gradle_lines[name_index]) - len(gradle_lines[name_index].lstrip())]
gradle_lines[code_index] = f"{indent_code}versionCode = {youhuyan_code}"
gradle_lines[name_index] = f'{indent_name}versionName = "{youhuyan_name}"'
gradle_file.write_text("\n".join(gradle_lines) + "\n", encoding="utf-8")
print(f"Applied: app version {youhuyan_name} ({youhuyan_code}), based on upstream {upstream_name} ({upstream_code}).")
