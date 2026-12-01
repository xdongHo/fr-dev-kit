<!--
KB_INDEX: {
  "title": "部署/JVM 参数/license 注册类故障模式排错（51 案例融合）",
  "stage": "error-analysis",
  "tags": ["部署", "JVM", "Tomcat", "license", "注册", "信创", "驱动", "案例排错"],
  "keywords": ["fineassist未知异常", "tools.jar", "QuickEdit", "SIGABRT", "注册服务无法启动", "D盘权限", "MAC 漂移", "虚拟网卡", "加密类重复加载", "bes.lic.txt", "aarch64", "libgobject", "setenv nacos", "tomcat-maxPostSize", "flood-stage read-only", "启动慢 59s"],
  "summary": "部署与注册全谱系：启动类（tools.jar 缺失、QuickEdit 冻结 stdout、服务账户盘符权限、aarch64 架构）/ 注册类（Docker 虚拟网卡 MAC 漂移、加密类重复加载 Pod 重启、lic 放资源目录）/ 驱动上传 customlib / 信创系统库依赖。51 工单案例融合",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 1 处）"
  }
-->

# 部署 / JVM 参数 / license 注册类故障模式排错

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 1 处）

> 融合自 Ares Wiki 51 个真实工单案例。

## 一、启动/部署失败
> ⚠ FR10：FVS（FineVis）可视化看板为 FR11 独有（11.0+装插件），FR10 完全不支持——大屏需求 FR10 只能用决策报表+绝对布局模拟【版本速查表 FVS 类】

| 症状 | 真因与解法 | 案例 |
|------|-----------|------|
| 部署向导报「fineassist 未知异常」平台进不去（lsb_release 报错是**伴生噪音**） | **JDK 缺 tools.jar**（JRE 或精简 JDK）；换完整 JDK 并拷 tools.jar | SLA-377126 |
| Windows 前台黑框启动卡住（日志停住无异常） | **QuickEdit 快速编辑模式**：黑框内点选冻结 stdout；改后台/服务方式启动，勿误判 jar 冲突 | SLA-382870 |
| Linux 运行中进程被 SIGABRT 杀死 | messages 里 `killed by SIGABRT`，查系统层（glibc/内核），非应用崩溃 | REPORT-167948 |
| TOMCAT 注册服务后无法启动 | **服务登录账户对 D 盘目录无权限**；服务账户改盘符权限 | SLA-381492 |
| 纯净部署包起不来 `cannot execute`（aarch64） | 架构不匹配：aarch64 环境用 ARM 包 | SLA-352904 |
| FVS 调度缺系统库 | 缺 `libgobject-2.0.so.0` 等；补系统依赖（Chrome 系依赖见 frm决策报表与FVS.md §四） | SLA-383317 |
| setenv.sh nacos 内容被清理 | 双节点独立部署 FDL 集群重启失败：升级/重启脚本清理 setenv；固化配置 | SLA-385330 |
| 信创达梦/OB-MySQL 外接库重启后平台未启动 | **JDBC 驱动未上传**（customlib）；先传驱动再切库 | REPORT-167804/169717 |
| Windows 加载 Kingbase 驱动后 Tomcat 起不来 | 驱动与 JDK/环境兼容 | SLA-383677 |
| tomcat 启动慢 59s | 前 30s 是 JVM/Tomcat 扫 jar 属正常值；别按故障治 | SLA-365210 |
| `-Dtomcat-maxPostSize=-1` | 模板预览异常（POST 超限），调 server.xml maxPostSize | SLA-375640 |
| bi7-web 部署失败 | 容器启动超运维平台阈值 | SLA-384949 |
| 部署 ops 失败 portMapping 被忽略 | 配置文件修改未生效（回退默认 9200），核配置加载 | SLA-363798 |
| /usr/local/bin/runc 被优先解析 | PATH 优先级，调 PATH | SLA-382998 |
| 内网拉不到 postgresql 镜像 | 内网镜像源/离线导入 | SLA-376153 |
| OPS bi 容器改 root 用户 | 容器用户权限 | SLA-380805 |
| tomcat 低版本漏洞 | 升级 Tomcat/SSL/TLS 配置加固 | SLA-371196 |
| ES `flood-stage` 触发 read-only 封锁 | 磁盘水位 95% 触发只读；清磁盘+解除只读 | SLA-383202 |
| Windows 模板丢失 | 回收站找回（部署目录误删） | REPORT-169819 |
| 备份失败 | 外置库字段被手动改长度，恢复字段定义 | REPORT-168173 |
| OPS 分区备份还原 | 平台自带还原对运维平台组件的边界 | SLA-378012 |
| tomcat temp *.tmp (deleted) | 临时文件句柄，正常清理行为 | SLA-365267 |
| 邮件 454 Relay access denied | SMTP 中继授权 | SLA-377586 |

---

## 二、JVM 参数速查（结合 OOM 组）

| 参数 | 场景 |
|------|------|
| Xmx 与物理内存配比 | Xmx ≤ 物理内存 60-70%；K8s limit > Xmx+堆外（REPORT-169337） |
| 同机多服务 | 堆内外总和逐进程核算（REPORT-170646） |
| `MALLOC_ARENA_MAX=1` | glibc 内存 arena 膨胀（REPORT-168474） |
| `-Djava.awt.headless=true` | 无显示环境必需（SSH 启动消失案例） |
| 两组 Xmx 冲突 | 后置生效，`ps -ef` 看最终值（SLA-378004） |
| swap | 关闭以缩短 Full GC（REPORT-171114） |

---

## 三、license 注册失败
> ⚠ FR10：本地容器认证（Docker 扫码）为 FR11 新增；FR10 无【版本速查表 权限 类】

| 症状 | 根因与解法 | 案例 |
|------|-----------|------|
| 正式环境注册不上（本地机器认证） | **绑定到 Docker 虚拟网卡，重启后 MAC 漂移**；lic 绑定物理网卡/容器认证 | SLA-380194 |
| 本地容器认证报类型/内容不匹配（K8S BES） | **加密类重复加载**；Pod 级重启恢复 | REPORT-169224 |
| 三分诊兜底文案/30007 | lic 类型/序列号/集群状态（见 登录单点认证.md §三） | SLA-376203/382679 |
| 前台上传 lic 失败 | 放入工程资源目录后重启恢复 | REPORT-170525 |
| `bes.lic.txt is not exist` | BES 环境 lic 文件路径/权限 | SLA-380795 |
| 「系统未注册或访问人数超过注册限制」 | 并发超限或未注册生效；核对注册状态与并发数 | SLA-375613 |
| K8s 重启 reportID 变动注册失败 | reportID 变化需重新绑定 | REPORT-171297 |

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| SLA-377126 | fineassist 未知异常=缺 tools.jar，lsb_release 是噪音 |
| SLA-382870 | 黑框卡住=QuickEdit 冻结 stdout |
| SLA-381492 | 服务启动失败=账户无 D 盘权限 |
| SLA-380194 | 注册不上=Docker 虚拟网卡 MAC 漂移 |
| REPORT-169224 | K8S BES 加密类重复加载，Pod 重启 |
| REPORT-167804/169717 | 信创驱动未上传重启后起不来 |
| SLA-383202 | ES flood-stage read-only=磁盘水位 |
| SLA-378004 | 两组 Xmx 后置生效 |
| SLA-365210 | 启动 59s 属正常扫描 |
| REPORT-171297 | K8s 重启 reportID 变动 |

## 邻接
- OOM 与 Xmx 规划 → OOM内存溢出.md
- OPS 容器 customlib → 登录单点认证.md §二 / 升级兼容与插件.md
- 信创部署知识 → comm 已有 ckzl/lc/fr11_knowledge/deploy-cluster部署集群/
