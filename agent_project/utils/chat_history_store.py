import json
import os

from utils.path_tool import get_abs_path

# 历史消息目录
CHAT_HISTORY_DIR = get_abs_path("chat_history")

# 构建历史消息文件路径
def _history_file_path(session_id: str) -> str:
    return os.path.join(CHAT_HISTORY_DIR, f"{session_id}.json")

# 加载历史消息
def load_messages(session_id: str) -> list[dict]:
    os.makedirs(CHAT_HISTORY_DIR, exist_ok=True) # 创建目录
    # 构建文件路径
    file_path = _history_file_path(session_id)
    # 如果文件不存在，返回空列表
    if not os.path.exists(file_path):
        return []
    # 尝试读取文件内容
    try:
        with open(file_path, "r", encoding="utf-8") as file_obj:
            messages = json.load(file_obj) # 读取文件内容
        # 如果读取到的内容是列表，返回列表
        if isinstance(messages, list):
            return messages
    except Exception:
        return []

    return []

# 保存历史消息到文件中
def save_messages(session_id: str, messages: list[dict]) -> None:
    os.makedirs(CHAT_HISTORY_DIR, exist_ok=True) # 创建目录
    file_path = _history_file_path(session_id) # 构建文件路径
    # 保存消息到文件
    with open(file_path, "w", encoding="utf-8") as file_obj:
        json.dump(messages, file_obj, ensure_ascii=False, indent=2)

# 追加消息到历史消息文件
def append_message(session_id: str, role: str, content: str) -> None:
    messages = load_messages(session_id) # 加载历史消息
    messages.append({"role": role, "content": content}) # 添加新消息
    save_messages(session_id, messages) # 保存更新后的历史消息
