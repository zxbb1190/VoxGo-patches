# VoxGo 客户端自动更新补丁仓库

**下载 VoxGo 完整安装包**　[前往官网](https://voxgo.cn/#download) · [前往 GitHub 主仓库下载最新版](https://github.com/zxbb1190/VoxGo_game_voice_trans/releases/latest)

这里的 ZIP 文件仅供 VoxGo 客户端自动更新使用。**请勿手动解压补丁或用它覆盖安装目录。**

已安装 VoxGo？打开 **设置 → 关于 → 检查更新**，按提示操作即可。客户端会自动匹配当前版本和包型，并验证数字签名和文件完整性。

## VoxGo automatic updates

**Download the full app** from the [official website](https://voxgo.cn/en/#download) or the [latest release in the main repository](https://github.com/zxbb1190/VoxGo_game_voice_trans/releases/latest).

The ZIP files here are for the VoxGo updater only. Do not extract them into your installation folder. If you already have VoxGo, open **Settings → About → Check for updates**.

## Maintenance

The main project's release workflow transfers only public update files in short-lived branches. The receiving workflow checks every chunk and digest. Only branches under `incoming/` can publish releases. Branches under `probe/` exercise the transfer without publishing. Existing published files are never overwritten. The signing key stays with the main project.
