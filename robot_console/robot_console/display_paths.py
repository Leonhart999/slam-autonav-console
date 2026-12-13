"""仅用于界面展示，不改变配置或文件操作使用的实际路径。"""
import os


def shown(path):
    """Path for display on the page: the home directory written as ~."""
    home = os.path.expanduser('~')
    return '~' + path[len(home):] if path == home or path.startswith(home + '/') else path
