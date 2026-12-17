# VoxGo 增量更新

这里存放 VoxGo 客户端自动获取的增量包和更新清单。客户端会检查数字签名、文件摘要和本地安装版本。请勿将增量 ZIP 直接解压覆盖现有安装。

手动下载请前往 [VoxGo 官网](https://voxgo.cn/) 或 [完整安装包](https://github.com/zxbb1190/VoxGo_game_voice_trans/releases/latest)。

## Automatic updates

This repository hosts patch payloads and inventories for VoxGo. Use the app's updater to validate the signed route and apply the correct files. For manual installation, download the [full packages](https://github.com/zxbb1190/VoxGo_game_voice_trans/releases/latest).

## Maintenance

The main project's release workflow transfers only public update files in short-lived branches. The receiving workflow checks every chunk and digest. Only branches under `incoming/` can publish releases. Branches under `probe/` exercise the transfer without publishing. Existing published files are never overwritten. The signing key stays with the main project.
