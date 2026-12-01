<!--
KB_INDEX: {
  "title": "iframe 嵌入/跨域/HTTPS 证书类故障模式排错（34 案例融合）",
  "stage": "error-analysis",
  "tags": ["iframe", "跨域", "HTTPS", "证书", "PKIX", "嵌入集成", "案例排错"],
  "keywords": ["iframe 打印无反应", "sandbox", "sameorigin", "SecurityError", "Blocked a frame", "同源策略", "PKIX path building failed", "SSL UNTRUSTED", "协议不一致", "307 重定向", "跨域打印", "jQuery 冲突", "jTDS", "父页跨站", "X-Frame-Options"],
  "summary": "iframe 嵌入与 HTTPS 全谱系：打印/导出无反应先排 sandbox 属性 / sameorigin 与跨站父页 / PKIX 证书链 / 部分手机 UNTRUSTED / HTTP-HTTPS 协议混用 / 307 重定向风暴 / 跨域打印 jQuery 冲突。34 工单案例融合",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 1 处）"
  }
-->

# iframe 嵌入 / 跨域 / HTTPS 证书类故障模式排错

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 1 处）

> 融合自 Ares Wiki 34 个真实工单案例。

## 一、iframe 嵌入

### 打印/导出「点了没反应」——先排 sandbox（SLA-378983）
- 症状：模板链接直接打开打印正常；**内嵌 iframe 后点打印/导出没反应**；控制台 `SecurityError: Failed to read a named property 'print' from 'Window'`
- 根因：**外层 iframe 的 sandbox 属性**限制，不是跨域部署问题（常见误判）
- 解法：客户系统外层 iframe 去掉/放宽 sandbox（加 `allow-modals allow-same-origin` 等）

### 其他嵌入模式
> ⚠ FR10：FVS（FineVis）可视化看板为 FR11 独有（11.0+装插件），FR10 完全不支持——大屏需求 FR10 只能用决策报表+绝对布局模拟【版本速查表 FVS 类】
| 症状 | 根因与解法 | 案例 |
|------|-----------|------|
| iframe 嵌入 sameorigin 验证问题 | 嵌入校验配置，核对同源白名单 | SLA-383797 |
| 直接访问成功、iframe 失败 | **父页域名与 BI IP 跨站** + HT 头；同源改造或 cookie 属性 | SLA-378846 |
| `SecurityError: Blocked a frame with origin` | 跨源 frame 访问被同源策略阻止；改 postMessage/同源 | SLA-362398/382183 |
| iframe 嵌入平台目录加载慢 | **97 个 307 重定向**由资源根路径引用触发；修正资源引用路径 | SLA-372378 |
| iframe 嵌入模板异常请求（平台偶发） | 嵌入请求链路重复/异常，抓包比对 | SLA-379256 |
| 报表嵌入无横向滚动条 | 嵌入容器宽高与自适应配置 | REPORT-170349 |
| 嵌入式子报表不自适应展示不全 | 子报表自适应属性 | REPORT-170909 |
| 报表嵌入访问 FVS 异常 | 第三方菜单链接配置，**FVS 被当 CPT 用**（viewlet 类型不对） | SLA-375476 |
| web 组件嵌外部链接不加载 | 跨源链接被组件限制 | SLA-379766 |
| BI 嵌入 Safe 桌面应用 JS_SHA256 异常 | Node.js 环境下 JS 加密函数识别异常 | REPORT-167953 |
| 仪表板嵌入后无法导出 excel | 嵌入上下文缺导出依赖/权限 | SLA-380451 |
| 升级 11 后嵌入系统 OA 表单入库乱码 | 同 WEB-INF 下编码配置冲突 | REPORT-168084 |
| FVS 内嵌浏览器启动失败（设计器） | Chromium 未启动/被安全软件拦（见 40x组） | REPORT-170314/171787 |

---

## 二、HTTPS / 证书
> ⚠ FR10：FineKey 容器化一键部署为 FR11 新增；FR10 传统安装包部署【版本速查表 部署 类】

| 症状 | 根因与解法 | 案例 |
|------|-----------|------|
| `SSLHandshakeException: PKIX path building failed` | **证书链不完整/不受信**：导入完整证书链到 JDK truststore（keytool -import），或服务端配全链 | SLA-367984/382213 |
| H5 部分手机提示 SSL UNTRUSTED | 证书链在部分移动端不完整；补中间证书 | REPORT-171879 |
| HTTP 页面调 HTTPS 资源弹窗一直加载 | **协议不一致**混用；统一 https | REPORT-168374 |
| H5 访问失败：HTTPS 请求实际响应 HTTP | 前置代理未正确启用 TLS，代理配置 | REPORT-167738 |
| 钉钉集成添加应用报错 | **JDK SSL 环境**问题（JCE/证书），补 JDK 配置 | REPORT-171778 |
| 微信集成 PKIX | 服务器 curl 通但 Java 侧不受信：JDK truststore 导证书 | SLA-382213 |
| 一键应用 SSLException | install 200 但 body SSL 错误，网关 TLS 配置 | SLA-380849 |
| 外网 IP:443 是老证书 | 换域名后证书未同步；更新绑定 | SLA-384658 |
| 替换 SSL 证书时端口被占用 | nginx 原证书端口被占用，释放端口 | SLA-381535 |
| OBS 连接 SdkTLSSocketFactory PKIX | 华为 OBS 证书链 | FDL-24549 |
| Docker push 走 HTTPS 失败 | 仓库协议/证书配置 | SLA-382188 |
| SQL Server 外接库 SSL `Unexpected rethrowing` | JDBC SSL 握手不兼容，**改用 jTDS 驱动**连接 | REPORT-168070 |
| OEM 安卓证书申请失败 | 安全服务域名变更 | REPORT-170737 |

---

## 三、跨域打印/导出专项

- **跨域打印 jQuery 冲突**（SLA-368831）：嵌入页面与 FR 页面 jQuery 版本冲突致自定义打印无反应；隔离 JS 环境
- **iframe load 回调 closeSession 中断 PDF 下载线程**（SLA-374730）：三方调用打印接口慢/无法打印，11.5.13 修复（见 集群负载与会话.md §五）
- 嵌入后导出 excel 失败（SLA-380451）
- 打印 sandbox 限制（§一）

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| SLA-378983 | iframe 打印无反应=sandbox 属性，勿误判跨域 |
| SLA-367984/382213 | PKIX=证书链导入 truststore |
| REPORT-171879 | 部分手机 UNTRUSTED=中间证书缺失 |
| REPORT-168374 | HTTP/HTTPS 混用弹窗一直加载 |
| SLA-372378 | 97 个 307=资源根路径引用 |
| SLA-368831 | 跨域打印 jQuery 冲突 |
| SLA-374730 | closeSession 中断 PDF 下载 11.5.13 修复 |
| SLA-375476 | FVS 被当 CPT 用（viewlet 类型） |
| REPORT-168070 | SQL Server SSL 改 jTDS |
| SLA-362398 | SecurityError 跨源 frame |

## 邻接
- 反代路径 404 → 40x访问异常.md §一
- 第三方 Cookie 单点 → 登录单点认证.md §二
- X-Frame 点击劫持防护 → 安全漏洞加固.md §四
