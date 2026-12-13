# 网站发布

生产地址为 [gdut.czy.ee](https://gdut.czy.ee/)。正常发布只需推送到 main。拉取请求运行校验，生产任务会检查仓库、分支、当前提交和测试结果。部署环境仅允许 main 分支，不设人工审核。

## 权限与目录

- 在 GitHub 的 production 环境配置 `GDUT_DEPLOY_HOST`、`GDUT_DEPLOY_KNOWN_HOSTS`、`GDUT_DEPLOY_KEY`。三项分别是服务器地址、通过可信渠道核实的 OpenSSH 主机键记录和站点专用密钥。只在部署步骤中注入。
- 服务器使用没有 sudo 权限的系统账号 `gdut-publish`。家目录和 SSH 授权文件由管理员持有。其公钥前设置 `restrict,command="/usr/bin/python3 -I /usr/local/libexec/gdut-site-receive.py"`。接收器由管理员从 [receive.py](receive.py) 单独安装，归 root 所有，权限 0755。更新仓库不会远程更换服务器端程序。
- 根路径 `/srv/gdut.czy.ee` 下，`automation` 和 `automation/releases` 归发布用户所有，权限 0755。`automation/staging` 和 `automation/state` 权限 0700。初始化时将一份已验证的静态页面放在 `releases/<入口文件哈希前12位>`，令 `automation/current` 指向该目录，然后令站点根路径下的 `current` 指向 `automation/current`。
- Caddy 以 `/srv/gdut.czy.ee/current` 为站点目录，提供 HTTPS 与静态文件。首页和 credits.txt 每次验证缓存。带哈希的 `/assets/` 可以长期缓存。源站自检用本机 443 端口、正式域名和有效证书。站点源码、密钥和脚本位于站点目录之外。
- 切换前验证归档总哈希、单文件哈希、命名、文件类型和脚本引用的分块集合。接收器仅接受发布、查询和回滚指令。未提供远程 shell。

## 回滚

源站验证失败会自动恢复切换前的目录。若发布后发现画面或交互异常，可在 [Campus 工作流](https://github.com/FoyonaCZY/GDUT-Campus/actions/workflows/campus.yml) 选择 Run workflow，分支选 main，operation 选 rollback，revision 填入需要撤回的线上版本的完整 40 位提交哈希。接收器核对当前版本后切回上一版。正常发布会保留近期的 CI 版本及原始手动发布目录。下一次 main 推送会重新构建。

公网校验从独立网络核对文件内容。公网暂时无法访问时，任务会报告失败，需区分网络故障和源站故障。
