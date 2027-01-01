from __future__ import annotations

import os
import re


def new_app_inject_into_project(
    folder_name: str, pascal_name: str, snake_name: str
) -> None:
    """
    新 app 注入到 project

    Args:
        folder_name (str): app 文件夹名. eg: computer-book
        pascal_name (str): app 驼峰命名. eg: ComputerBook
        snake_name (str): app 蛇形命名. eg: computer_book
    """

    # 1. 打开 api/routes/api.py 文件，创建路由
    import_line = (
        f"from apps.app_{folder_name}.api import router as {folder_name}_router"
    )
    include_router_line = (
        f"router.include_router({folder_name}_router, "
        f'tags=["{pascal_name} 类"], prefix="/{snake_name}s")'
    )

    def get_new_content(
        pattern: str | re.Pattern[str], content: str, new_line: str
    ) -> str:
        last_match = re.findall(pattern, content)
        if last_match:
            last_position = content.rfind(last_match[-1]) + len(last_match[-1])
        else:
            last_position = 0

        content = content[:last_position] + "\n" + new_line + content[last_position:]
        return content

    api_file_path = os.path.join(".", "api", "routes", "api.py")
    with open(api_file_path, "r+", encoding="utf8") as f:
        content = f.read()
        # 找到最后一个 from ... import ...
        content = get_new_content(r"from \S+ import \S+ as \S+", content, import_line)
        # 找到最后一个 router.include_router(...)
        content = get_new_content(
            r"router.include_router\([^)]*\)", content, include_router_line
        )

        f.seek(0)
        f.write(content)
        f.truncate()

    # 2. 打开 db/base.py 导入 models
    db_file_path = os.path.join(".", "db", "base.py")
    with open(db_file_path, "r+", encoding="utf8") as f:
        content = f.read()

        # 找到最后一个 from ... import ... 语句
        last_import_match = re.findall(r"from \S+ import \S+", content)
        if last_import_match:
            last_import_position = content.rfind(last_import_match[-1]) + len(
                last_import_match[-1]
            )
        else:
            last_import_position = 0

        # 构建新的内容，添加新的导入语句
        content = (
            content[:last_import_position]
            + "\n"
            + f"from apps.app_{snake_name}.model import {pascal_name}"
            + content[last_import_position:]
        )

        # 找到 __all__ 赋值语句
        all_match = re.search(r"__all__ = \[(.*?)\]", content)
        if all_match:
            all_entries = re.findall(r"\"(\w+)\"|\'(\w+)\'", all_match.group(1))
            all_entries = [
                entry[0] if entry[0] else entry[1] for entry in all_entries
            ]  # 处理元组结果
            all_entries.append(pascal_name)
            updated_all = ", ".join(f'"{entry}"' for entry in all_entries)
            content = (
                content[: all_match.start()]
                + f"__all__ = [{updated_all}]"
                + content[all_match.end() :]
            )

        f.seek(0)
        f.write(content)
        f.truncate()
