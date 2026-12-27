# 尤湖沿音乐

Android 与 iOS 双端音乐播放器项目。基于成熟开源项目进行二次开发，保留各上游项目的版权、许可证和第三方声明。

> **当前状态：已建立双端源码子模块关联，尚未完成品牌定制、自动构建或 APK/IPA 发布。** 本仓库当前不包含已签名安装包。

## 目标

- Android：以 [AnhePlayer-Mobile](https://github.com/raclen/AnhePlayer-Mobile) 为主要底座。
- iOS：以 [Moumusic](https://github.com/jiajia2222/Moumusic) 为主要底座。
- 双端分别维护原生工程、构建流程和发布产物；统一产品名称、图标、品牌文案与使用体验。
- 音源由用户自行导入和管理，不在应用中预置未经授权的第三方音源。
- 仅提供合法授权范围内的播放、缓存或下载能力。

## 源码获取

Android 与 iOS 上游项目已通过 Git 子模块关联，版本固定在本仓库记录的提交点。克隆本项目时请递归获取子模块：

```bash
git clone --recurse-submodules https://github.com/huqingci1234/youhuyan-music-app.git
```

如果已经克隆主仓库，再执行：

```bash
git submodule update --init --recursive
```

子模块源代码仍由各自上游仓库托管；主仓库保存的是上游提交引用，并非把两套上游历史和全部文件复制进同一个 Git 历史。后续如需把代码改为主仓库内可直接维护的副本，将另行评估迁移方式。

## 上游项目与许可证

| 平台 | 上游项目 | 上游许可证/义务 |
|---|---|---|
| Android | [AnhePlayer-Mobile](https://github.com/raclen/AnhePlayer-Mobile) | GPL-3.0；同时保留 OuterTune、InnerTune 及第三方组件声明 |
| iOS | [Moumusic](https://github.com/jiajia2222/Moumusic) | 按具体文件/组件适用 LGPL-3.0-only、GPL-3.0-only 等许可证；第三方组件另有各自许可证 |

必须随源码保留上游版权声明、完整许可证文本、修改说明及第三方 notices。不同来源代码按各自适用许可证处理，不以单一许可证声明覆盖全部组件。正式发布前逐项复核许可证兼容性与源码提供义务。

## 目录

```text
android/                 Android 上游源码子模块
ios/                     iOS 上游源码子模块
docs/                    产品说明、设计与发布文档（待完善）
THIRD_PARTY_NOTICES.md   第三方来源、版权与许可证清单（待源码核验后完善）
```

## 构建与发布

- 已新增 GitHub Actions 双端测试构建工作流：Android 运行测试并生成 Debug APK；iOS 生成未签名 IPA。
- iOS 构建需要 macOS 与 Xcode；IPA 的安装和分发受 Apple 签名/描述文件及侧载方式限制。
- 签名私钥、证书密码和 keystore 不得提交到仓库；仅通过 GitHub Actions Secrets 等安全配置使用。
- Android 正式升级包必须沿用同一签名密钥。
- 首次双端 CI 已自动触发，正在运行；构建结果以 Actions 页面为准。Debug APK 仅供测试，iOS 未签名 IPA 不能直接作为已签名正式安装包。

## 当前进度

- [x] 创建独立 Public 仓库
- [x] 确认 Android 与 iOS 候选上游及许可证方向
- [x] 建立 Android 与 iOS 上游子模块关联
- [ ] 完整拉取并核验双端源码与第三方许可证
- [ ] 完成品牌与界面定制
- [x] 配置双端自动测试构建工作流
- [ ] 首次双端 CI 构建通过并核验产物
- [ ] 完成真机测试与发布

## 声明

本项目为独立二次开发项目，与上游作者及相关音乐平台无官方隶属关系。上游项目名称、作者、版权和许可证信息以各自仓库及源文件中的声明为准。
