# V500 本地配置

通过系统环境变量或 IDE 运行配置给脚本提供凭据。用 PowerShell 设置时，从同一个终端启动程序，例如运行 `python .\CombineTestToolsMain.py`。

| 环境变量 | 用途 |
| --- | --- |
| `JENKINS_API_TOKEN` | Jenkins API 访问令牌 |
| `JENKINS_API_USERNAME` | Jenkins API 账户，可覆盖脚本中的默认账户 |
| `JENKINS_LOGIN_USERNAME`、`JENKINS_LOGIN_PASSWORD` | Jenkins 表单登录账户和密码 |
| `JENKINS_LOGIN_COOKIE` | 可选的 Jenkins 表单登录 Cookie |
| `GLOBAL_AD_API_TOKEN` | 全局广告查询服务要求的令牌 |
| `ONLINE_API_USERNAME`、`ONLINE_API_PASSWORD` | 单独运行 `OnlineApi.py` 的示例账户和密码 |
