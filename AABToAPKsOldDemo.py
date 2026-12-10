# -*- coding: utf-8 -*-
"""使用老中台项目 ID 的签名信息，将本地 AAB 转换为 universal APKS。"""

import argparse
import base64
import binascii
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from FindPathForTools import find_bundletool_path, find_java_path
from JenkinsGetAAB import get_single_parameters


def parse_arguments() -> argparse.Namespace:
    """读取项目 ID 和本地 AAB 路径。"""
    parser = argparse.ArgumentParser(
        description="通过老中台项目 ID 获取签名信息，并把本地 AAB 转成 universal APKS。"
    )
    parser.add_argument("project_id", help="老中台项目 ID，例如 40828000")
    parser.add_argument("aab_path", type=Path, help="本地 .aab 文件的绝对或相对路径")
    return parser.parse_args()


def validate_aab_path(aab_path: Path) -> Path:
    """验证并标准化 AAB 文件路径。"""
    resolved_path = aab_path.expanduser().resolve()
    if not resolved_path.is_file():
        raise FileNotFoundError(f"AAB 文件不存在：{resolved_path}")
    if resolved_path.suffix.lower() != ".aab":
        raise ValueError(f"输入文件必须是 .aab：{resolved_path}")
    return resolved_path


def resolve_tool_path(tool_name: str, configured_path: str) -> Path:
    """将注册表中配置的工具路径转换为可用文件路径。"""
    tool_path = Path(configured_path)
    if not tool_path.is_file():
        raise FileNotFoundError(
            f"未找到{tool_name}：{tool_path}\n"
            "请在工具箱设置中配置 JavaPath 和 BundletoolPath。"
        )
    return tool_path


def get_signing_parameters(project_id: str) -> dict[str, Any]:
    """从老中台查询项目对应的签名信息。"""
    if not project_id.strip().isdigit():
        raise ValueError("项目 ID 必须为数字。")

    parameters = get_single_parameters(project_id.strip())
    required_keys = {"alias", "alias_password", "password", "key_store"}
    missing_keys = required_keys.difference(parameters)
    if missing_keys:
        raise ValueError(f"老中台返回的签名信息不完整，缺少：{', '.join(sorted(missing_keys))}")
    return parameters


def write_keystore(encoded_keystore: str, destination: Path) -> None:
    """将老中台返回的 Base64 签名文件写入临时目录。"""
    try:
        destination.write_bytes(base64.b64decode(encoded_keystore, validate=True))
    except (binascii.Error, ValueError) as error:
        raise ValueError("老中台返回的签名文件不是有效的 Base64 内容。") from error


def convert_aab_to_apks(aab_path: Path, project_id: str) -> Path:
    """生成与输入 AAB 同目录同名的 universal APKS 文件。"""
    java_path = resolve_tool_path("Java", find_java_path())
    bundletool_path = resolve_tool_path("bundletool.jar", find_bundletool_path())
    output_path = aab_path.with_suffix(".apks")
    if output_path.exists():
        raise FileExistsError(f"输出文件已存在，为避免覆盖已取消：{output_path}")

    signing_parameters = get_signing_parameters(project_id)
    with tempfile.TemporaryDirectory(prefix="aab_sign_") as temporary_directory:
        keystore_path = Path(temporary_directory) / "legacy.keystore"
        write_keystore(signing_parameters["key_store"], keystore_path)

        command = [
            str(java_path),
            "-jar",
            str(bundletool_path),
            "build-apks",
            "--mode=universal",
            f"--bundle={aab_path}",
            f"--output={output_path}",
            f"--ks={keystore_path}",
            f"--ks-pass=pass:{signing_parameters['password']}",
            f"--ks-key-alias={signing_parameters['alias']}",
            f"--key-pass=pass:{signing_parameters['alias_password']}",
        ]
        completed_process = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    if completed_process.returncode != 0:
        error_message = completed_process.stderr.strip() or completed_process.stdout.strip()
        raise RuntimeError(f"bundletool 转换失败：\n{error_message}")
    if not output_path.is_file():
        raise RuntimeError("bundletool 未生成 APKS 文件。")
    return output_path


def main() -> int:
    """执行命令行入口。"""
    arguments = parse_arguments()
    try:
        aab_path = validate_aab_path(arguments.aab_path)
        output_path = convert_aab_to_apks(aab_path, arguments.project_id)
    except (FileNotFoundError, RuntimeError, ValueError, OSError) as error:
        print(f"转换失败：{error}", file=sys.stderr)
        return 1

    print(f"转换成功：{output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
