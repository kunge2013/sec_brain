# _config - 配置脚本

## 说明

_config 目录存放 sec_brain 的**自动化脚本**和**配置文件**。

## 脚本说明

| 脚本 | 功能 |
|------|------|
| `capture.py` | 快速捕获新笔记 |
| `capture_oop.py` | 捕获脚本（面向对象版本） |
| `daily.py` | 自动创建每日笔记 |
| `organize.py` | 自动整理分类笔记 |
| `query.py` | 查询笔记 |
| `search.py` | 搜索笔记 |

## sec_brain 统一命令行工具

`sec_brain` 提供统一的命令行接口，所有功能可通过 `secbrain` 或 `python -m sec_brain` 调用。

### 命令列表

| 命令 | 功能 | 使用示例 |
|------|------|---------|
| `capture` | 快速捕获 | `secbrain capture -c "笔记内容"` |
| `project` | 项目管理 | `secbrain project create --name "项目名"` |
| `summarize` | 笔记总结 | `secbrain summarize --inbox` |
| `link` | 建立关联 | `secbrain link create --source A.md --target B.md` |
| `organize` | 整理 Inbox | `secbrain organize --confirm` |
| `search` | 搜索笔记 | `secbrain search 关键词` |
| `query` | 知识问答 | `secbrain query 问题` |
| `daily` | 每日笔记 | `secbrain daily create` |

### 使用方法

#### 快速捕获

```bash
# 基本用法
secbrain capture - -c "一条快速想法"

# 带标题和标签
secbrain capture -c "笔记内容" -t "标题" --tags tag1,tag2

# 预览模式
secbrain capture -c "内容" --dry-run
```

#### 项目管理

```bash
# 创建项目
secbrain project create --name "新项目" --goal "项目目标" --tags tag1,tag2

# 列出所有项目
secbrain project list

# 按状态筛选
secbrain project list --status active

# 更新项目状态
secbrain project update --name "项目名" --status completed

# 添加任务
secbrain project update --name "项目名" --add-task "新任务"

# 归档项目
secbrain project archive --name "项目名"
```

#### 笔记总结

```bash
# 总结单个笔记
secbrain summarize --note "笔记路径.md"

# 总结 Inbox 所有笔记
secbrain summarize --inbox

# 总结指定目录
secbrain summarize --dir "02_Areas/编程"
```

#### 建立关联

```bash
# 创建单向链接
secbrain link create --source "A.md" --target "B.md"

# 创建双向链接
secbrain link create --source "A.md" --target "B.md" --bidirectional

# 建议关联
secbrain link suggest --note "Python学习.md"

# 自动关联 Inbox
secbrain link auto --inbox

# 列出所有链接
secbrain link list
```

#### 整理 Inbox

```bash
# 仅分析（预览）
secbrain organize --dry-run

# 确认并执行整理
secbrain organize --confirm

# 整理并自动创建链接
secbrain organize --confirm --auto-link
```

#### 搜索笔记

```bash
# 基本搜索
secbrain search 关键词

# 限制结果数量
secbrain search 关键词 --limit 20
```

#### 知识问答

```bash
# 提问
secbrain query "Python 的列表推导式是什么？"
```

#### 每日笔记

```bash
# 创建今日笔记
secbrain daily create

# 查看今日笔记
secbrain daily today

# 创建指定日期笔记
secbrain daily create --date 2026-02-27

# 列出最近的笔记
secbrain daily list --limit 10
```

## JSON 输出

所有命令都支持 `--json` 参数，输出 JSON 格式：

```bash
secbrain capture -c "内容" --json
```

## 依赖要求

- Python 3.7+
- 无额外依赖（仅使用标准库）

## 安装方法

```bash
# 将 sec_brain 模块复制到 vault 根目录
cp -r sec_brain /root/workspace/knowage_mgr/

# 创建别名或软链接
alias secbrain='python -m sec_brain'
```

## 相关文档

- `../PARA实践流程.md` - PARA 方法详细说明
- `../使用说明.md` - 使用说明文档
- `../sec_brain.md` - AI 系统提示词
