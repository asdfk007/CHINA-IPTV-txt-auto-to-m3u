# CHINA-IPTV 自动转换

上游：https://github.com/xisohi/CHINA-IPTV

1. 创建一个自己的 GitHub 仓库（建议名 `iptv`，分支 `main`；仅在你有权公开再分发列表时使用公开仓库）。
2. 将本包解压后全部文件（包括隐藏目录 `.github`）提交到仓库根目录。
3. GitHub Settings → Actions → General 确认允许 Actions，且工作流有写入权限。Actions → Update IPTV playlists → Run workflow。
4. 首次成功后，在 `playlists/README.md` 查看全部列表。Kodi 使用对应文件的 Raw URL。

例如：`https://raw.githubusercontent.com/你的用户名/iptv/main/playlists/Unicast/anhui/mobile.m3u`。
汇总：`playlists/Unicast.m3u`、`playlists/Multicast.m3u`、`playlists/TV.m3u`。

每小时第 17 分钟运行（UTC，调度可能延迟），只在内容变化时提交。保留相对路径、频道分组、台标，同名不同 URL 均保留，同名同 URL 去重；没有 URL 的模板生成空 M3U，不应订阅。跳过不认识的协议和来源说明。没有自动测速、鉴权或转发，不保证播放可用。组播通常需要相应运营商网络。e.xml 原样复制，未自动启用 EPG。上游未授权的内容请不要公开再分发。

GitHub 公开仓库的定时任务长期无活动可能被自动禁用；Kodi 也需配置自动刷新。私有仓库 Raw 通常需要身份验证，不建议将访问令牌放在订阅 URL 中。

本地运行：`python3 convert.py /path/to/CHINA-IPTV /path/to/new-output-directory`。
