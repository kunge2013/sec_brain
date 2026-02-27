# sec_brain 安装指南

## 概述

`sec_brain` 是一个用于管理基于 PARA 方法论的知识库的命令行工具。它提供统一命令来管理笔记、项目、搜索、关联等。

## 系统要求

- Python 3.7 或更高版本
- 无额外依赖（仅使用标准库）

## 安装方法

### 方法 1: 直接使用（推荐）

1. 将 `sec_brain` 目录复制到你的 vault 根目录：

```bash
# 如果 sec_brain 目录在其他位置
cp -r sec_brain /path/to/your/vault/
```

2. 创建别名以便于访问：

```bash
# 添加到 ~/.bashrc 或 ~/.zshrc
alias secbrain='python3 -m sec_brain'

# 重新加载配置
source ~/.bashrc
```

### 方法 2: 作为 Python 包安装

```bash
# 从源码安装
pip install -e .

# 或者使用 pyproject.toml
python3 -m pip install -e .
```

安装后，可以直接使用 `secbrain` 命令：

```bash
secbrain capture -c "测试笔记"
```

### 方法 3: 创建启动脚本

1. 创建启动脚本 `secbrain.sh`：

```bash
#!/bin/bash
python3 -m sec_brain "$@"
```

2. 设置执行权限：

```bash
chmod +x secbrain.sh
```

3. 移动到 PATH 路径：

```bash
sudo mv secbrain.sh /usr/local/bin/secbrain
```

## 验证安装

```bash
# 查看帮助
secbrain --help

# 测试捕获命令
secbrain capture -c "测试笔记"

# 测试每日笔记
secbrain daily create
```

## 配置

### 设置默认 Vault 路径

默认 vault 路径是 `/root/workspace/knowage_mgr`。你可以通过以下方式修改：

1. **命令行参数**：
```bash
secbrain --vault /path/to/your/vault capture -c "笔记"
```

2. **修改 cli.py** 中的 `DEFAULT_VAULT_PATH`：
```python
DEFAULT_VAULT_PATH = Path("/your/custom/path")
```

### 创建项目笔记模板

在 `Templates/` 目录下创建自定义模板，可以手动创建或通过命令行创建：

```bash
# 创建项目笔记模板
secbrain project create --name "模板项目" --goal "项目模板示例"
```

## 卸载

```bash
# 如果使用 pip 安装
pip uninstall sec-brain

# 如果使用别名
# 从 ~/.bashrc 或 ~/.zshrc 中删除 alias 行

# 删除 sec_brain 目录
rm -rf /path/to/vault/sec_brain
```

## 故障排除

### 模块未找到错误

如果看到 `ModuleNotFoundError`，确保：
1. `sec_brain` 目录在正确的位置
2. Python 路径包含该目录
3. 使用 `-m` 参数：`python3 -m sec_brain`

### 权限错误

确保对 vault 目录有写权限：

```bash
chmod -R u+rw /path/to/vault
```

### 中文编码问题

如果遇到编码问题，确保：
1. 系统使用 UTF-8 编码
2. Python 版本支持 UTF-8（Python 3.x 默认支持）

## 更多信息

- 查看完整命令文档：`secbrain --help`
- 查看特定命令帮助：`secbrain <command> --help`
- 例如：`secbrain project create --help`
