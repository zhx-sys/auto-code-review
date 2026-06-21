"""
这是一个故意写满各种问题的测试代码，
用于验证自动 Code Review 工具的四个维度检测能力。
"""
import os, sys, json, re, time, random, subprocess
from typing import Any

# ---------- 风格问题 ----------
# 多余空行


class user_manager:
    """命名不符合规范，缩进混用"""

    def __init__(self, username, Password):
        self.username = username
        self.password = Password # 行尾有空格

    def get_user(self,id):  # 参数缺少空格
        if id == 1:
            return {"name": self.username, "pwd": self.password}
        else:return None  # 冒号后没空格

    def UpdatePassword(self, new_password):
        self.password = new_password
        print("密码已更新") 

# ---------- 质量问题 ----------
def divide(a, b):
    """未处理除零异常"""
    return a / b

def read_file_unsafe(path):
    """捕获范围过大"""
    try:
        with open(path) as f:
            return f.read()
    except:
        return None

def process_data(items):
    """使用裸 except + 遍历时修改列表"""
    for i in range(len(items)):
        try:
            items[i] = int(items[i])
        except:
            items.pop(i)
    return items

# ---------- 安全问题 ----------
API_KEY = "sk-abc123def456ghi789jkl"
DATABASE_PASSWORD = "admin123!@#"

def query_user(user_id):
    """SQL 注入风险"""
    sql = "SELECT * FROM users WHERE id = " + user_id
    return sql

def run_cmd(cmd):
    """命令注入风险"""
    os.system(cmd)

def run_shell(script):
    """shell=True 风险"""
    subprocess.call(script, shell=True)

def dynamic_exec(code):
    """代码注入风险"""
    exec(code)

# ---------- 可维护性问题 ----------
def complex_function(x, y, z, mode, options, logger, cache, retries, timeout, backoff):
    """参数过多 + 圈复杂度过高"""
    result = None
    
    if mode == "A":
        if x > 0:
            if y > 0:
                if z > 0:
                    result = x * y * z
                else:
                    if x > y:
                        result = x - y
                    else:
                        result = y - x
            else:
                if z > 0:
                    result = x + z
                else:
                    result = x
        else:
            if y > 0:
                result = y
            else:
                result = 0
    elif mode == "B":
        if options.get("flag1"):
            if options.get("flag2"):
                if options.get("flag3"):
                    if options.get("flag4"):
                        result = "deeply nested"
                    else:
                        result = "flag4 off"
                else:
                    result = "flag3 off"
            else:
                result = "flag2 off"
        else:
            result = "flag1 off"
    elif mode == "C":
        for i in range(retries):
            try:
                if cache.get(f"key_{i}"):
                    if timeout > 0:
                        if backoff > 0:
                            time.sleep(backoff)
                            result = cache.get(f"key_{i}")
                        else:
                            result = cache.get(f"key_{i}")
                    else:
                        result = "timeout is 0"
                else:
                    result = f"miss_{i}"
            except Exception as e:
                logger.error(f"retry {i}: {e}")
                continue
    else:
        result = "unknown"
    
    return result


class GodClass:
    """一个类做了太多事情"""

    def connect_db(self):
        pass

    def send_email(self, to, subject, body):
        pass

    def generate_pdf(self, data):
        pass

    def parse_xml(self, xml_str):
        pass

    def upload_to_s3(self, file_path):
        pass

    def resize_image(self, img, w, h):
        pass

    def validate_form(self, form_data):
        pass

    def calculate_tax(self, income):
        pass

    def schedule_meeting(self, attendees, time):
        pass

    def backup_files(self):
        pass
