# _config - 配置脚本

## 说明

_config 目录存放 sec_brain 的**自动化脚本**和**配置文件**。

## 脚本说明

| 脚本 | 功能 |
|------|------|
| `capture.py` | 快速捕获新笔记（OOP版本） |
| `capture.sh` | 捕获脚本启动器 |
| `capture_oop.py` | 捕获脚本（面向对象版本） |
| `capture_oop.sh` | OOP版本启动器 |
| `daily.py` | 自动创建每日笔记 |
| `organize.py` | 自动整理分类笔记 |
| `query.py` | 查询笔记 |
| `search.py` | 搜索笔记 |

## 使用方法

### 快速捕获
```bash
cd _config
python capture.py
# 或
./capture.sh
```

### 创建每日笔记
```bash
cd _config
python daily.py
```

### 搜索笔记
```bash
cd _config
python search.py 关键词
```

## 依赖要求

- Python 3.x
- 需要安装相关依赖库（如需要）

## 相关文档

- [[PARA实践流程.md]] - PARA 方法详细说明
- [[../使用说明.md]] - 使用说明文档
