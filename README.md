# api-auto-testing-framework 接口自动化测试项目

基于 **pytest + requests** 的数据驱动接口自动化框架：从 Excel 读取 22 条接口用例，按业务链路顺序执行，完成 HTTP 请求、JSONPath/数据库断言、JSON/SQL 数据提取与变量传递，并输出 **Allure 测试报告**与**按日期命名的运行日志**。

被测服务为本地 Mock API（`http://127.0.0.1:18080`，Docker 部署），数据库为 MySQL（`127.0.0.1:3306`，库 `api_testing`）。

---

## 一、目录结构

```text
api-auto-testing-framework/
├── README.md                 # 本项目说明（本文件）
├── run.py                    # 一键执行入口：运行 pytest + 生成 Allure HTML 报告
├── conftest.py               # pytest 夹具与钩子：数据复位/销毁、全局变量、日期日志
├── pytest.ini                # pytest 与日志基础配置
├── config/                   # 环境配置包
│   ├── __init__.py
│   └── config.py             # BASE_URL、用例文件路径、MySQL 连接信息
├── data/                     # 测试数据目录
│   ├── api_test_cases.xlsx   # 用例文件（核心数据）
│   └── api_test_data.py      # 预留/空文件，当前流程未使用
├── testcases/                # 测试用例包
│   ├── __init__.py
│   └── test_runner.py        # 用例执行主流程（TestRunner）
├── utils/                    # 工具封装包
│   ├── __init__.py
│   ├── Template.py           # Jinja2 变量替换
│   ├── analysis_data.py      # 解析用例 → requests 请求参数
│   ├── send_request.py       # HTTP 请求 & MySQL 单值查询
│   ├── base_case.py          # 断言/提取字段统一解析基类
│   ├── assert_utils.py       # HTTP 断言 & JDBC 断言
│   ├── extract_utils.py      # JSON 提取 & JDBC 提取
│   ├── allure_utils.py       # Allure 模块/场景/标题初始化
│   ├── excel_utils.py        # 读取 Excel、eval_value 解析
│   └── logging_utils.py      # 独立日志配置示例（未接入主流程）
├── files/                    # 上传样例文件目录
│   └── demo.txt
├── logs/                     # 运行日志输出目录
├── reports/                  # Allure 结果与 HTML 报告
│   └── <YYYYMMDD>/
│       ├── json_report/      # pytest 产出的 Allure 原始结果
│       └── html_report/      # allure generate 生成的 HTML 报告
├── .idea/                    # PyCharm 工程配置（非运行必需）
└── .pytest_cache/            # pytest 运行缓存（可忽略）
```

> 各目录下的 `__pycache__/` 为 Python 字节码缓存，无需手工维护。

---

## 二、各文件作用说明

### 1. 根目录

| 文件 | 作用 |
|---|---|
| `run.py` | 一键运行入口。调用 `pytest.main` 执行 `testcases/test_runner.py`，把 Allure 原始结果写入 `reports/<YYYYMMDD>/json_report`（`--clean-alluredir` 先清空），再执行 `allure generate` 生成 `reports/<YYYYMMDD>/html_report`。 |
| `conftest.py` | pytest 钩子与夹具集合：<br>① `reset_test_data`：`scope="session", autouse=True`，会话开始前调用 `POST /api/_admin/reset` 复位到种子数据，会话结束后再次调用复位销毁/恢复数据（清理失败只告警，不覆盖用例失败）；<br>② `all_data`：`scope="session"` 的全局变量字典，供用例间共享 `TOKEN`、`USER_ID`、`IDEM_KEY`、`ORDER_ID` 等变量，结束时清空；<br>③ `pytest_configure`：把日志文件动态设为 `./logs/api_test_YYYYMMDD.log`，覆盖 `pytest.ini` 中的固定路径。 |
| `pytest.ini` | pytest 日志配置：`log_file`（默认 `./logs/test.log`，实际被 conftest 钩子覆盖为日期文件）、日志级别 `info`、文件/控制台日志格式与时间格式、`log_cli=True`。 |

### 2. `config/` 环境配置包

| 文件 | 作用 |
|---|---|
| `config/config.py` | 全局配置：`BASE_URL`（被测试服务地址）、`EXCEL_FILE`（用例文件相对路径）、`SHEET_NAME='TestCases'`、MySQL 连接参数（`DB_HOST/DB_PORT/DB_USERNAME/DB_PASSWORD/DB_DATABASE/DB_CHARSET`）。修改环境或账号只需改此处。<br>**注意**：仓库中的 `config/config.py` 为脱敏模板，所有字符串配置项已置空，首次运行前请填入本地环境地址、用例路径与 MySQL 连接信息。 |

### 3. `data/` 测试数据目录

| 文件 | 作用 |
|---|---|
| `api_test_cases.xlsx` | 数据驱动用例文件，22 条用例按业务链编排（TC002–TC023），含 3 个 Sheet：<br>• `TestCases`：第 1 行中文字段名、第 2 行英文 key（程序按此读取）、第 3 行起为用例数据；每行一条用例；<br>• `FieldSpec`：18 个字段的数据格式规范（是否必填、类型、示例、解析规则 + 通用约定）；<br>• `Readme`：用例文件整体说明与执行顺序。<br>（注意：该文件当前被 WPS/Excel 打开时可能被占用，重新生成前先关闭。） |
| `api_test_data.py` | 预留文件，目前为空，主流程未引用。 |

### 4. `testcases/` 测试用例包

| 文件 | 作用 |
|---|---|
| `test_runner.py` | 定义 `TestRunner` 类。导入时通过 `read_excel()` 读取全部启用用例（`is_true is True`），用 `@pytest.mark.parametrize('case', data_list)` 按行顺序执行。`test_login(self, case, all_data)` 单条用例主流程：<br>① `Template(all_data, case).template_render()` 渲染 `{{变量}}`；<br>② `allure_init(case)` 写入 Allure 模块/场景/标题；<br>③ `analysis_data(case)` 解析请求参数；<br>④ `send_http_request(**requests_data)` 发送请求；<br>⑤ `Assert(case)` 执行 `http_assert` + `jdbc_assert`；<br>⑥ `Extract(case, all_data)` 执行 `json_extract` + `jdbc_extract` 写回全局变量。 |
| `__init__.py` | 包标识文件。 |

### 5. `utils/` 工具封装包

| 文件 | 作用 |
|---|---|
| `excel_utils.py` | ① `read_excel(filepath, sheet, keys_row=2, values_row=3)`：以第 2 行为 key、第 3 行起为数据组装字典列表，仅保留 `is_true is True` 的行；<br>② `eval_value(value)`：单元格取值解析——`None`/空白字符串原样返回，非字符串（int/float/bool/datetime）原样返回，字符串先尝试 `eval`（支持 JSON、数字、`True/False`、Python 元组与 `b"..."`），失败则返回原字符串；<br>③ `get_root_path(*filepath)`：获取项目根目录/拼接项目内路径。 |
| `Template.py` | `Template(all_data, case).template_render()`：先用 `jinja2.Template(str(case)).render(all_data)` 把 `{{TOKEN}}` 等占位符替换为全局变量值，再 `eval` 还原为 Python 对象。类名文件首字母大写。 |
| `analysis_data.py` | `analysis_data(case)`（`@allure.step('1.解析请求数据')`）：拼接 `BASE_URL + path`，用 `eval_value` 解析 `params/data/json/files/headers`，组装 `requests_data` 字典；以 JSON 文本形式挂载 Allure 附件 `解析数据结果`（`default=str` 兜底 `files` 中的 bytes）；返回给请求层。 |
| `send_request.py` | ① `send_http_request(**requests_data)`：`requests.request(**requests_data)` 发送请求、记录响应日志并返回响应对象；<br>② `send_jdbc_conn(sql, index=0)`：按 `config.py` 创建 pymysql 连接，执行 SQL 取 `fetchone()[index]`，无结果行抛 `AssertionError`，用后关闭游标与连接。 |
| `base_case.py` | `BaseCase(case)`：统一用 `eval_value` 解析 `check/expected/sql_check/sql_expected/jsonExData/sqlExData` 六项断言与提取字段，供 `Assert`、`Extract` 继承复用。 |
| `assert_utils.py` | `Assert(BaseCase)`：<br>① `http_assert(res)`：`check == "status_code"` 时断言状态码；`check` 非空时按 JSONPath 取值（取第 1 个匹配 `[0]`）与 `expected` 比较；`check` 留空时退化为文本包含断言 `expected in res.text`。均写入 Allure 附件（`HTTP断言结果`）。<br>② `jdbc_assert()`：`sql_check` 与 `sql_expected` 均非空时查询数据库并比较（`JDBC断言结果`）。 |
| `extract_utils.py` | `Extract(BaseCase)`（初始化额外接收 `all_data`）：<br>① `json_extract(res)`：按 `jsonExData` 的 `{"变量名": "JSONPath"}` 提取响应值，写入 `all_data[key]`，并挂 Allure 附件（`JSON提取内容`）；<br>② `jdbc_extract()`：按 `sqlExData` 的 `{"变量名": "单值 SELECT"}` 查询数据库，写入 `all_data[key]` 并挂附件（`JDBC提取内容`）。 |
| `allure_utils.py` | `allure_init(case)`：调用 `allure.dynamic.feature/story/title` 设置报告中的模块、场景、标题（`ID:<id> - <title>`）。 |
| `logging_utils.py` | 独立日志配置示例脚本（`logging.basicConfig(level=INFO)` + 示例日志），当前未被主流程导入，不属于执行链路。 |

### 6. 运行产物目录

| 目录 | 作用 |
|---|---|
| `files/` | 上传测试用本地文件目录（含 `demo.txt`）；当前 `TC020` 上传使用的是用例内联 `b"hello mock"`，不依赖磁盘文件。 |
| `logs/` | 日志输出目录。`conftest.py` 生效后生成 `api_test_YYYYMMDD.log`（如 `api_test_20261218.log`）；若脱离项目根目录运行或钩子未生效，则回落到 `pytest.ini` 的 `test.log`。 |
| `reports/<YYYYMMDD>/json_report/` | pytest 运行时 `--alluredir` 产出的 Allure 原始 JSON 结果。 |
| `reports/<YYYYMMDD>/html_report/` | `allure generate` 生成的静态 HTML 报告，可直接用浏览器打开 `index.html`。 |

---

## 三、执行流程

```text
会话开始
  └─ conftest 夹具 reset_test_data：POST /api/_admin/reset（复位种子数据）
       └─ pytest 参数化按用例行顺序逐条执行 test_login：
            1. Template 渲染变量占位符 {{TOKEN}} 等
            2. allure_init 写入报告元数据
            3. analysis_data 解析请求数据 + 附件记录
            4. send_http_request 发送 HTTP 请求
            5. Assert.http_assert（JSONPath / status_code / 文本包含）
            6. Assert.jdbc_assert（可选，SQL 断言）
            7. Extract.json_extract（可选，写入全局变量）
            8. Extract.jdbc_extract（可选，写入全局变量）
会话结束
  └─ conftest 夹具 teardown：再次 POST /api/_admin/reset（恢复种子态）
  └─ run.py 调用 allure generate 生成 HTML 报告
```

### 用例链路（22 条，TC002–TC023）

- **鉴权**：TC002 未登录拦截 → TC003 错误密码 → TC004 登录成功（提取 `TOKEN`，并从库中提取 `IDEM_KEY`）→ TC005 查询当前登录信息。
- **用户生命周期**：TC006 初始总数 3 → TC007 新建 `dave`（提取 `USER_ID`）→ TC008 重复创建 40901 → TC009 总数 4 → TC010 查询 → TC011 改昵称 → TC012 缺参 40001 → TC013 删除 204 → TC014 再查 40401 → TC015 总数回到 3。
- **订单生命周期**：TC016 创建订单（提取 `ORDER_ID`、`ORDER_NO`）→ TC017 用 `{{IDEM_KEY}}` 幂等重放命中种子订单 → TC018 总数 6 → TC019 按 `{{ORDER_ID}}` 查询。
- **系统能力**：TC020 文件上传 → TC021 指定状态码 503（纯文本，`status_code` 断言）。
- **注销失效**：TC022 退出登录 → TC023 已注销 token 再访问返回 40100。

> 用例之间依赖变量传递，**必须整表按顺序执行**；单独执行某条用例（如 `-k TC007`）会因缺少前置变量失败。数据复位不再作为一条用例出现在 Excel 中，而由 `conftest.py` 会话夹具完成。

---

## 四、环境依赖与运行方式

### 依赖

- Python 3.x
- Python 包：`pytest`、`requests`、`openpyxl`、`jsonpath`、`pymysql`、`jinja2`、`allure-pytest`
- Allure 命令行工具：需已安装并加入 `PATH`（用于 `allure generate` 与打开报告）
- 被测服务：Mock API `http://127.0.0.1:18080` 与 MySQL `127.0.0.1:3306`（库 `api_testing`）已启动

### 运行

首次运行前，先在 `config/config.py` 中填入本机环境信息（`BASE_URL`、`EXCEL_FILE`、`SHEET_NAME` 以及 MySQL 连接参数；仓库中字符串配置项默认置空）。

```bash
# 在项目根目录执行（推荐）
python run.py
```

执行后：

- 日志：`logs/api_test_YYYYMMDD.log`
- Allure 原始结果：`reports/<YYYYMMDD>/json_report/`
- HTML 报告：`reports/<YYYYMMDD>/html_report/index.html`

也可单独执行 pytest（仅产出 Allure 原始结果，需自行 `allure generate`）：

```bash
pytest ./testcases/test_runner.py --alluredir ./reports/xxx/json_report --clean-alluredir
```

---

## 五、字段与数据规范

用例文件各字段的写法和解析规则统一维护在 `data/api_test_cases.xlsx` 的两个说明 Sheet 中：

- **`FieldSpec`**：18 个字段的必填性、数据格式/类型、填写示例、解析规则与说明，底部附通用约定（表结构、空单元格、`eval_value` 解析规则、变量占位、类型一致）。
- **`Readme`**：用例文件用途、执行顺序、请求头/占位符/提取与断言约定。

维护用例时请保持：第 1 行中文名不动、第 2 行英文 key 不改名、第 3 行起一行一条用例；`is_true` 必须为布尔值 `TRUE/FALSE`；`expected` / `sql_expected` 类型必须与断言实际值严格一致。
