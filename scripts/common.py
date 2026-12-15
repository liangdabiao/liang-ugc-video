"""配置读取：环境变量优先，其次项目根目录 .env，最后兼容旧的 ~/.metaso-ugc/.env。

密钥只在本机读取，不写进 skill 目录、不打印。
"""
import os
import pathlib

# skill 目录：<...>/liang-ugc-video/scripts/common.py
_SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _find_project_root():
    """向上找 .workbuddy 目录，它的上一级就是项目根目录。

    找不到（独立安装/单目录分发）时，退回 skill 目录的上一级。
    """
    for p in _SKILL_ROOT.parents:
        if p.name == ".workbuddy":
            return p.parent
    return _SKILL_ROOT.parent


PROJECT_ROOT = _find_project_root()
ENV_FILES = [
    PROJECT_ROOT / ".env",
    pathlib.Path.home() / ".metaso-ugc" / ".env",
]
DEFAULT_BASE = "https://metaso.cn"


def _load_env_file():
    values = {}
    for env_file in ENV_FILES:
        if not env_file.exists():
            continue
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


_FILE_VALUES = _load_env_file()


def env_file_hint():
    """告诉用户密钥该写在哪。"""
    return str(ENV_FILES[0])


def setting(name, default=""):
    """取一个配置项：环境变量优先，其次项目 .env，空值视为没填。"""
    value = os.environ.get(name) or _FILE_VALUES.get(name) or ""
    return value or default


def require(name, hint):
    value = setting(name)
    if not value:
        raise SystemExit(
            f"缺少 {name}：{hint}（写进 {env_file_hint()} 或设成环境变量）"
        )
    return value


def api_key():
    return require(
        "METASO_API_KEY",
        "在秘塔控制台 https://metaso.cn/minimax-h3-console 创建",
    )


def base_url():
    return setting("METASO_BASE_URL", DEFAULT_BASE).rstrip("/")


def auth_headers():
    return {"Authorization": f"Bearer {api_key()}", "Content-Type": "application/json"}
