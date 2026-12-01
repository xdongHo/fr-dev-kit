<!--
KB_INDEX: {
  "title": "数据集/SQL 报错类故障模式排错（167 案例融合）",
  "stage": "error-analysis",
  "tags": ["数据集", "SQL", "存储过程", "ORA", "数据重复", "程序数据集", "案例排错"],
  "keywords": ["数据重复膨胀", "存储过程中间表", "DELETE INSERT SELECT", "ORA-12520", "ORA-12899", "无效的模式名", "无效数字", "value already present", "Duplicate entry", "duplicate key", "terms 超限", "多 Sheet 共用数据集", "懒加载", "程序数据集", "JSON 数据集", "varchar 小数", "下推 SQL"],
  "summary": "数据集与 SQL 报错全谱系：存储过程固定中间表无并发隔离致数据膨胀重复（本地正常远程并发才复现）/ 数据库侧报错速查（ORA/KSQL/约束冲突）/ SQL 慢（下推/多 Sheet 重复执行/控件影响）/ 数据集类型坑（程序数据集 jar、varchar 被识别小数、预览与前端不一致）。167 工单案例融合",
  "version": "FR10/11 通用（基础概念与操作，两版行为一致）"
  }
-->

# 数据集 / SQL 报错类故障模式排错

> **适用版本**：FR10/11 通用（基础概念与操作，两版行为一致）

> 融合自 Ares Wiki 167 个真实工单案例。纪律：**先区分「SQL 本身的问题」还是「FR 取数/展示链路的问题」**——把 FR 生成的执行 SQL 放数据库工具跑一遍是第一分界线。

## 〇、第一分界线判据

| 数据库工具直接跑 SQL | 结论方向 |
|---------------------|---------|
| 也慢/也报错 | SQL/数据库侧问题（本文 §一/§二） |
| 正常、FR 侧异常 | FR 取数链路问题（§三）或下推改写差异（§四） |

---

## 一、存储过程数据集：数据膨胀重复（高频且极易误判，SLA-365997）

### 症状
- 报表页面同一行重复 N 次/笛卡尔放大；**数据集单独预览正常**；**本地设计器不重复、部署服务器/远程访问才重复**；多人同时看就重复；升级后所有存储过程报表开始重复；时好时坏

### 根因
存储过程用**固定物理中间表**做 `DELETE → INSERT → SELECT`，**无并发隔离**：
- 多个会话/请求同时触发存储过程，A 会话 DELETE 后 B 会话也 INSERT，SELECT 读到混合数据 → 膨胀重复
- 本地单请求执行永远正常（本地正常、远程并发才膨胀——这就是判别锚）

### 解法（可操作）
- 会话级隔离：中间表加会话标识列（`SESSION_ID`/GUID 传入），DELETE/INSERT/SELECT 全程带会话过滤
- 或改用临时表（`CREATE GLOBAL TEMPORARY TABLE ... ON COMMIT DELETE ROWS`，Oracle）/ 表变量（SQL Server）
- 或存储过程改为纯查询（把中间表加工上移到数仓/T+1）
- 排查口诀：**「数据集预览正常 + 模板预览重复 + 服务器才复现」→ 先查存储过程中间表并发隔离，别去改报表设计**

---

## 二、数据库侧报错速查表

| 报错 | 真因与解法 | 案例 |
|------|-----------|------|
| `ORA-12520` | Oracle 监听拒绝新连接（进程数满）→ 所有人无法登录平台；查 Oracle processes/sessions 上限 | SLA-379005 |
| `ORA-12899` | 字段长度超限（QUERY 327/255）→ 日志同步失败；截断或扩列；连带 ORA-28000 账号锁 | SLA-358927 |
| `无效的模式名[FR_FINEDB]` | 达梦驱动新版要求库名=模式名，改 db.properties URL | REPORT-168788 |
| `无效数字` | 10→11 版迁移后关联数据集对 varchar 的 GROSS 字段隐式转换失败；显式 TO_NUMBER/清洗 | SLA-376990 |
| `column this_.dicsortrule does not exist` | 表结构与实体不匹配（升级后列缺失/缓存），核表结构 | SLA-367557 |
| `BatchUpdateException: right truncation` | FINE_CONF_ENTITY 列写入超长，检查写入值长度 | SLA-374021 |
| `Duplicate entry ... PRIMARY` | INSERT VALUES 含 NULL 进主键 / 主键勾选含业务字段；主键设计修正 | SLA-362862/FDL-23582 |
| `Violate unique constraint on FINE_PACK_FILTER` | 平台配置写入唯一约束冲突，清重复配置行 | SLA-367018 |
| `value already present`（用户同步） | 职务 ID 列为空/父部门校验字段空值导致树数据集同步冲突；清洗源数据空值 | REPORT-170364 |
| Inceptor `terms 超限`/`exprs exceeded 50000` | ES 下推子句数超限；调 expr_children_limit 或改下推配置 | REPORT-168813/SLA-375311 |
| `Packet for query is too large` | MySQL max_allowed_packet 调大 | REPORT-170448 |

---

## 三、FR 取数链路问题

### 1. varchar 字段被识别为小数（SLA-369353）
- FR 11 数据集把 varchar 识别成小数，小数位显示异常；数据集列类型修正（字段类型重定义/CAST）

### 2. 数据集预览与前端查询结果不一致（SLA-377343）
- 数据集预览有值、模板预览无值；排查报表引擎参数链路与数据集参数传递差异

### 3. 修改 SQL 后模板解析失败（REPORT-168157）
- FR10 修改 SQL 后模板 XML 异常 → 普通预览解析失败；XML 特殊字符转义问题（&、< 未转义），改回合法 XML

### 4. 程序数据集
- **依赖第三方 jar 版本不一致**（REPORT-171334）：报错体现的 jar 版本与现场提供的不一致；核对 WEB-INF/lib 与插件目录的 jar 版本；规避方案=改用 JSON 数据集（Web 接口取数）
- **数据更新后预览不刷新**（REPORT-168296）：服务器数据集变化后需重编辑保存模板/重启才生效；检查数据集缓存策略
- **JSON 程序数据集无法取数**（SLA-375193）：改用新建 JSON 数据集方式承接

### 5. 同一 SQL 在 DBeaver 和 FDL 结果不一致（SLA-376806）
- 会话参数/时区/事务隔离差异；比对两边执行的最终 SQL（含隐式改写）

---

## 四、SQL 慢与下推

| 模式 | 要点 | 案例 |
|------|------|------|
| FR 生成复杂下推 SQL 慢 | BI 下推 SQL 21796ms 瓶颈在 PostgreSQL 执行，DBA 侧优化 | SLA-348190 |
| 多 Sheet 共用数据集重复执行 | 数据集执行次数与 Sheet 数量相关（不支持懒加载）；20s 数据集变 5 分钟报表；重构为一次取数+分 Sheet 过滤，或拆分模板 | SLA-359128 |
| 下拉树控件拖慢加载 | 二分法删除定位：删下拉树控件后 1 分钟→几秒；优化控件的 SQL | SLA-378594 |
| spark 约束传播 | `spark_sql_constraintPropagation_enabled` 影响下推条件展开 | SLA-374976/377011 |
| OD 宽表一条不返回 | SQL 本身有问题的表象掩盖；单批 65536 行卡住 | SLA-382111 |
| 分隔符写入 | selectdb-doris 3.1.4 写入无法自动处理分隔符 | SLA-377154 |

---

## 五、导出/展示侧数据异常（易混入 SQL 组）

- 大数据集导出数据异常 `IllegalArgumentException`（POI checkLen）：POI 单元格长度限制 32767，导出前截断长文本（SLA-363799）
- `divideMode=列表` + `=sum(H2)/sum(J2)` 解析异常：cptx 里除法模式与公式组合展示异常（SLA-374721）
- PSQLException 连接被关（SLA-384227）：23:00 固定窗口失败 = 数据库侧定时断连/备份窗口，错峰调度

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| SLA-365997 | 存储过程固定中间表无并发隔离→数据膨胀重复，本地正常远程并发才复现 |
| SLA-379005 | ORA-12520 连接数满致全员无法登录 |
| SLA-369353 | varchar 被识别为小数显示异常 |
| SLA-377343 | 数据集预览与前端查询不一致，查参数链路 |
| SLA-359128 | 多 Sheet 共用数据集不支持懒加载，执行次数×Sheet 数 |
| SLA-378594 | 二分法定位下拉树控件拖慢加载 |
| REPORT-171334 | 程序数据集 jar 版本不一致，改 JSON 数据集规避 |
| REPORT-168296 | 程序数据集更新后预览不刷新 |
| REPORT-170364 | 树数据集同步 value already present=职务 ID 空 |
| REPORT-168813 | Inceptor 下推 ES terms 超限 |
| SLA-376990 | 10→11 关联数据集「无效数字」隐式转换 |
| SLA-348190 | 下推 SQL 瓶颈在数据库执行 |

## 邻接
- 数据连接与驱动 → 数据连接驱动.md
- 数据库锁等待拖垮线程池 → CPU卡死宕机性能慢.md
- 权限过滤致 0 行 → 权限鉴权.md
