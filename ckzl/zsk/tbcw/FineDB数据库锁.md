<!--
KB_INDEX: {
  "title": "FineDB/配置库/锁类故障模式排错（17 案例融合）",
  "stage": "error-analysis",
  "tags": ["FineDB", "锁", "软删除表", "用户同步", "db.properties", "案例排错"],
  "keywords": ["FineDB 锁获取失败", "fine_soft_data", "fine_dep_role", "软删除表唯一约束", "db.properties 覆写", "db.script", "Duplicate key", "TopoLogyNode", "740 线程等连接", "资源占比分配", "displayname 路径"],
  "summary": "FineDB 与配置库排错：软删除表 fine_soft_data 唯一约束/主键冲突（用户同步高频）/ fine_dep_role 脏数据 NPE / FineDB 锁获取失败（内置库重复部署）/ ops 覆写 db.properties 密码不一致 / 连接池被占满。17 工单案例融合",
  "version": "FR10/11 通用（基础概念与操作，两版行为一致）"
  }
-->

# FineDB / 配置库 / 锁类故障模式排错

> **适用版本**：FR10/11 通用（基础概念与操作，两版行为一致）

> 融合自 Ares Wiki 17 个真实工单案例。

## 一、用户同步与 fine_soft_data（高频）

| 症状 | 根因与解法 | 案例 |
|------|-----------|------|
| 用户同步报错点名 `fine_soft_data` / SoftData | **软删除表唯一约束/主键冲突**：软删除数据残留占用唯一键；脏数据插件检测 → 清理软删除表冲突行 | SLA-383594/369466 |
| `FINE_SOFT_DATA` 主键冲突（脏数据处理后仍失败） | 软删除数据 + 主键序列错位；核对残留行后清理 | REPORT-168886 |
| 同步 NPE `can't find depRole by departmentId` | **fine_dep_role 中 departmentId 为空**（自行插入/修改用户表致脏数据）；补齐或清脏数据 | REPORT-168639 |
| 升级后用户同步 21300081 | fine_soft_data 唯一索引冲突（见 升级兼容与插件.md §二） | REPORT-170876 |
| 达梦库同步唯一键冲突 | 大小写敏感+源数据同职务不同 ID（见 数据连接驱动.md §四） | REPORT-171354 |

> 用户同步三连查：①fine_soft_data 软删除残留 ②fine_dep_role 空 departmentId ③源数据同部门同职务不同 ID。

---

## 二、FineDB 锁与连接池

- **FineDB 锁获取失败，工程未部署**（SLA-379051）：**内置库被重复部署/多处启动**——多个工程实例连同一内置库抢锁；确认单实例部署
- **740+ 线程等 FineDB 连接**（SLA-359671）：连接池被占满（RUNNABLE 卡 MSSQL 校验）——配合健康检查阻塞场景（REPORT-174327，见 CPU组 §三）核查配置库响应
- finedb 资源占比分配总和超限（FDL-24257）：升级后报 500，分配比例总和 ≤100%
- 定时任务卡 FineDB 获取连接（见 CPU组 §三健康检查案例）

---

## 三、db.properties / 内置库文件

| 症状 | 根因与解法 | 案例 |
|------|-----------|------|
| ops 改库密码后 FineDB 连接密码不一致 | **ops 会重新生成并覆写 db.properties，手工改不生效**；先恢复原密码重启，正式改密走平台外接配置同步 | SLA-380995 |
| 断电重启后工程起不来（db.script 被改） | 内置库 db.script 配置缺失/损坏；恢复 db.script 或备份还原 | REPORT-172332 |
| 外接 FineDB 备份失败 | External FineDB backup failed，查库侧权限/空间 | SLA-374450 |
| 迁移 oceanbase 过程 Duplicate key | 迁移工具与库行为差异，核对目标库唯一索引 | SLA-372998 |
| `Duplicate key com.fr.ops.bean.project.TopologyNode` | ops 拓扑节点数据重复，清重复配置 | SLA-381829 |
| finedb 查询表字段重复出现 | 表结构/查询口径 | SLA-378612 |
| 数据连接 Duplicate name | 数据连接重名冲突，重命名 | SLA-374420 |

---

## 四、日志表字段口径

- `fine_record_execute.displayname` 偶尔完整路径/无完整路径：记录口径随入口变化（REPORT-169615）
- `fine_record_operate` 模块与设置项全英文：i18n 编码存储，做映射表（SLA-369175，见 磁盘日志LogDB.md §二）
- 邮件发送在模板热度里显示为 Excel 分页导出：埋点入口归类口径（SLA-363931）

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| SLA-383594/REPORT-168886 | fine_soft_data 软删除表冲突清理 |
| REPORT-168639 | fine_dep_role 空 departmentId 致 NPE |
| SLA-379051 | 锁获取失败=内置库重复部署 |
| SLA-359671 | 740+ 线程等 FineDB 连接 |
| SLA-380995 | ops 覆写 db.properties 手改不生效 |
| REPORT-172332 | 断电 db.script 损坏 |
| FDL-24257 | 资源占比分配总和超限 |
| SLA-381829 | TopologyNode Duplicate key |

## 邻接
- 用户同步脏数据全流程 → 数据连接驱动.md §四
- FineDB 连接阻塞致无响应 → CPU卡死宕机性能慢.md §三
- 外接库迁移 → 升级兼容与插件.md §一
