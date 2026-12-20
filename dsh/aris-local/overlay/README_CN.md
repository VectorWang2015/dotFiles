# ARIS / DSH 0.3.0-rc.4 隔离候选

`0.1.1-local.6` 使用 npm 最新 `dsh-aris@0.1.1` runtime，保留已经验证的 83 个一级科研技能（资源提交 `2132036`）。上游最新 main `cc50a8d` 已核实但未混入此包：88 个一级技能、新角色与多个审稿后端需要独立审计。见[移植记录及验收边界](LOCAL-CHANGES.md)。

宿主只注册 runtime；挂载在 `research` 预设的 provider 才提供 ARIS 技能。使用新版 Document 替代 Office，不引入 tool-cordis，保留本机 Ralph 和压缩策略，不覆盖默认预设或所选模型。状态接口只在纯本机回环监听上提供给通过身份核对的浏览器所有者；远程可信主机或非回环绑定均不注册。状态页不是审稿完成的判定。

离线测试只做 Codex bridge 的初始化/工具列表，不执行 Codex、不调用模型。完整 Web 装配、历史会话和已鉴权审稿仍待另行验收；不要覆盖现有 Standard 或把本候选直接启用到 live。
