# 工具模块的职责拆分与兼容性

架构检查规则 v3 在提交 `b55ba049` 中报告，`fastapi_builder/utils.py` 共 475 行，超过 450 行上限。该文件负责环境检查、配置文件读写、应用与数据库配置，以及将新应用注册到项目中。

## 验收标准

- **UTILS-001** 将 `fastapi_builder/utils.py` 中至少一项完整职责拆到独立模块。按 v3 的计数方式，拆分后保留的文件和承接这些职责的每个文件均不超过 450 行。改动仅限于此次拆分及必要的兼容调整。
- **UTILS-002** 现有调用方仍可从 `fastapi_builder.utils` 导入 `check_env`、`read_conf`、`set_config_file_content`、`config_app` 和 `new_app_inject_into_project`。各函数的签名、返回值和异常行为保持不变。
- **UTILS-003** 在相同环境和输入下，`run --check`、`run --config` 和首次启动的输出、交互及副作用保持不变，包括依赖检查与安装、MySQL、PostgreSQL 和 SQLite 各自的检查与配置流程，以及数据库迁移的执行顺序。
- **UTILS-004** 对相同的初始文件和输入，配置读取结果及写入内容保持不变，包括 `fastapi-builder.ini`、`alembic.ini` 和 `core/.env` 的键名、赋值格式及同步和异步数据库连接串。执行 `startapp` 后，`api/routes/api.py` 中的路由导入与注册、`db/base.py` 中的模型导入与 `__all__` 内容和格式均与拆分前一致。
- **UTILS-005** 使用原架构检查规则 v3 复查整个仓库，`fastapi_builder/utils.py` 的超大文件问题消失，且相对拆分前没有新增架构问题。不得修改检查规则、调整行数上限或登记例外。
- **UTILS-006** 拆分后，仓库现有测试全部通过。
