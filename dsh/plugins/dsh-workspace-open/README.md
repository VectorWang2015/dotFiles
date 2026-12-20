# dsh-workspace-open

本地 DSH Web 插件。在会话头部显示「打开工作区」，使用 **DSH 宿主** 的默认文件管理器打开当前会话目录，而不是在浏览器机器上打开或在侧栏预览。

## 兼容与行为

- **1.3.0** 针对 DSH **0.3.0-rc.4** 验证，使用宿主的 React 19.3.1 与 Cordis 4.2.1。旧版的 `session/openWorkspacePath` 已移除；不做旧端点回退。
- 按钮注册在 `conversation.session.header.actions`（session 作用域的列表槽）。`slots.inject` 等待父槽声明，父槽重建或卸载时清理。窄窗口中标题旁的操作区可能被宿主裁切。
- 先用 `useProjection('workingDirectory')` 获取当前目录。投影未到达或为 `null` 时，使用 `useSessions(s => s.byId[sessionId]?.cwd)` 中的创建目录；没有有效目录时隐藏。不会选择其他会话或猜测宿主进程目录。
- 通过 `ctx.connection.rpc.call('/api', 'desktopFiles/open', { args: { request: { path } } })` 调用 `@deepseek-ai/dsh-api-workspace-files` 的 Host Remote。省略 `action` 和 `application`，按系统默认关联打开目录，而不是用 `reveal` 定位到父目录。直接使用 Connection 避免被预览插件接管，保留同源认证、rpcId 校验和 Host 权限、路径映射检查。
- 请求中禁止重复提交；业务错误、401、关联或连接异常显示在按钮中，可重试。插件 Host 部分不提供工具，不修改文件或会话，不产生模型消息。

## 离线测试

使用 Node 24 和已安装依赖、已构建（含 `packages/api/workspace-files/lib/typert.host.js`）的目标源码树：

```sh
node --test tests/*.test.mjs
DSH_CHECKOUT=/absolute/path/to/deepseek-harness-0.3.0-rc.4 node integration/run.mjs
```

单测执行 client factory，覆盖会话选择、目录更新、隐藏、错误、防重复及槽移除。集成测试检查 checkout 的槽声明和渲染位置，使用其 Cordis、SlotRegistry、React/jsdom 和 Connection RPC，模拟 session hooks 和 HTTP；成功请求必须能从该 checkout 生成的 Typert Host 契约查到端点、通过严格参数校验并分派到记录参数的替身。测试还覆盖父槽重建、401、rpcId 不匹配、业务错误和卸载。不启动服务、不访问线上、不运行原生打开命令；不代替部署后的真实页面与桌面验收。

## 打包与部署

原生 JS，无构建步骤。运行 `npm pack --pack-destination releases` 生成 `dsh-workspace-open-1.3.0.tgz`，只含 `lib/`、`cordis.patch.yml`、package 和 README。保留旧包供回退。

本目录是 dotFiles 维护源，部署目标为 `~/.dsh/plugins/dsh-workspace-open`。由主部署流程更新 profile 依赖 pin、锁文件及安装包，重新装配宿主并刷新既有 Web URL。勿假定 `file:` 安装与源文件完全隔离（安装器可能使用硬链接）。
