# sec_brain 知识管理系统 - 使用说明

## 概述

`sec_brain` 是一个基于 PARA 方法论的知识管理命令行工具，帮助用户快速捕获、整理、搜索和管理笔记。

## 快速开始

### 1. 安装

```bash
# 方法 1: 直接使用（已安装到 vault 目录）
cd /path/to/your/vault

# 创建别名（可选）echo "alias secbrain='python3 -m sec_brain'" >> ~/.bashrc
source. ~/.bashrc

# 方法 2: 作为 Python 包安装
pip install -e .
```

### 2. 验证安装

```bash
# 查看帮助
python3 -m sec_brain --help
# 或
secbrain --help
```

## 命令列表

| 命令 | 功能 | 快捷示例 |
|------|------|-----------|
| `capture` | 快速捕获笔记到 Inbox | `secbrain capture -c "内容"` |
| `project` | 项目管理 | `secbrain project create --name "项目"` |
| `summarize` | 笔记总结 | `secbrain summarize --inbox` |
| `link` | 建立关联链接 | `secbrain link create --source A.md --target B.md` |
| `organize` | 整理 Inbox | `secbrain organize --confirm` |
| `search` | 搜索笔记 | `secbrain search 关键词` |
| `query` | 知识问答 | `secbrain query "问题"` |
| `daily` | 每日笔记 | `secbrain daily create` |

---

## 命令详解

### capture - 快速捕获

将想法快速记录到 Inbox 目录。

#### 基本用法

```bash
# 最简单的捕获
secbrain capture -c "一条快速的想法"

# 带标题
secbrain capture -c "笔记内容" -t "笔记标题"

# 带标签
secbrain capture -c "内容" --tags python,编程

# 完整参数
secbrain capture -c "内容" -t "标题" --tags tag1,tag2 --to-organize "待整理说明"
```

#### 预览模式

```bash
# 预览不保存
secbrain capture -c "内容" --dry-run
```

#### JSON 输出

```bash
secbrain capture -c "内容" --json
```

---

### project - 项目管理

创建、列出、更新和归档项目。

#### 创建项目

```bash
# 创建项目
secbrain project create --name "新项目"

# 带目标
secbrain project create --name "项目名" --goal "项目目标描述"

# 带标签和领域
secbrain project create --name "项目名" --goal "目标" --area "编程" --tags tag1,tag2

# 指定子目录
secbrain project create --name "项目名" --directory "client/项目名"
```

#### 列出项目

```bash
# 列出所有项目
secbrain project list

# 按状态筛选
secbrain project list --status active
secbrain project list --status completed
secbrain project list --status archived

# 按领域筛选
secbrain project list --area "编程"
```

#### 更新项目

```bash
# 更新状态
secbrain project update --name "项目名" --status completed

# 添加任务
secbrain project update --name "项目名" --add-task "新任务描述"

# 更新目标
secbrain project update --name "项目名" --update-goal "新的目标描述"
```

#### 归档项目

```bash
# 归档到 04_Archives
secbrain project archive --name "项目名"

# 预览归档
secbrain project archive --name "项目名" --dry-run
```

---

### summarize - 笔记总结

生成笔记或目录的摘要。

#### 总结单个笔记

```bash
# 指定笔记路径
secbrain summarize --note "01_Projects/项目/笔记.md"

# 控制摘要长度
secbrain summarize --note "笔记.md" --max-length 300
```

#### 总结 Inbox

```bash
# 总结 Inbox 中所有笔记
secbrain summarize --inbox

# 保存到文件
secbrain summarize --inbox > summary.txt
```

#### 总结目录

```bash
# 总结指定目录
secbrain summarize --dir "02_Areas/编程"

# 总结项目目录
secbrain summarize --dir "01_Projects"
```

#### 输出保存

摘要默认输出到控制台，可通过重定向保存：

```bash
# 保存到文件
secbrain summarize --inbox > /path/to/summary.txt

# 保存为 Markdown
secbrain summarize --inbox > Daily/$(date +%Y-%m-%d)_summary.md

# JSON 格式
secbrain --json summarize --inbox > summary.json
```

---

### link - 建立关联

在笔记间创建 wikilink 关联。

#### 创建链接

```bash
# 创建单向链接
secbrain link create --source "笔记A.md" --target "笔记B.md"

# 创建双向链接
secbrain link create --source "笔记A.md" --target "笔记B.md" --bidirectional

# 使用完整路径
secbrain link create --source "01_Projects/项目/A.md" --target "02_Areas/主题/B.md"
```

#### 建议关联

```bash
# 建议相关笔记
secbrain link suggest --note "Python学习.md"

# 限制建议数量
secbrain link suggest --note "笔记.md" --limit 10
```

#### 自动关联

```bash
# 自动关联 Inbox 笔记
secbrain link auto --inbox

# 自动关联目录
secbrain link auto --dir "02_Areas"

# 预览自动关联
secbrain link auto --inbox --dry-run
```

#### 列出链接

```bash
# 列出所有链接
secbrain link list

# 列出指定笔记的链接
secbrain link list --note "笔记.md"
```

---

### organize - 整理 Inbox

将 Inbox 中的笔记自动分类归档到 PARA 结构。

#### 预览整理方案

```bash
# 仅分析不执行
secbrain organize --dry-run
```

#### 执行整理

```bash
# 确认并执行整理
secbrain organize --confirm

# 整理并自动创建关联链接
secbrain organize --confirm --auto-link
```

#### 整理流程

1. 扫描 Inbox/ 目录
2. 分析每篇笔记（标签、内容关键词）
3. 推荐目标目录（Projects/Areas/Resources）
4. 展示整理计划
5. 确认后移动文件并创建链接

---

### search - 搜索笔记

在笔记库中搜索关键词。

#### 基本搜索

```bash
# 搜索关键词
secbrain search python

# 搜索中文
secbrain search 编程
```

#### 限制结果

```bash
# 限制返回数量
secbrain search 关键词 --limit 20
```

#### 搜索结果

搜索结果按匹配度排序，显示：
- 笔记标题
- 文件路径
- 匹配分数
- 标签
- 创建时间
- 内容摘要

---

### query - 知识问答

基于笔记库回答问题。

#### 提问

```bash
# 提问
secbrain query "Python 的列表推导式是什么？"
secbrain query "如何使用 sec_brain 捕获笔记？"
```

#### 工作原理

1. 从问题中提取关键词
2. 搜索包含关键词的笔记
3. 返回相关笔记及包含关键词的段落

---

### daily - 每日笔记

创建和管理每日笔记。

#### 创建今日笔记

```bash
# 创建今日笔记
secbrain daily create

# 创建指定日期笔记
secbrain daily create --date 2026-02-27
```

#### 查看今日笔记

```bash
# 查看今日笔记内容
secbrain daily today
```

#### 列出每日笔记

```bash
# 列出最近的笔记
secbrain daily list

# 指定数量
secbrain daily list --limit 30
```

---

## 全局选项

### `--vault` 指定 Vault 路径

```bash
secbrain --vault /path/to/vault capture -c "内容"
```

### `--json` JSON 格式输出

```bash
secbrain --json capture -c "内容"
secbrain --json project list
```

---

## 工作流程示例

### 典型工作流

```bash
# 1. 快速捕获想法
secbrain capture -c "需要学习 Python 装饰器" -t "Python 装饰器学习" --tags python

# 2. 查看 Inbox
ls -la Inbox/

# 3. 整理 Inbox
secbrain organize --dry-run  # 先预览
secbrain organize --confirm   # 确认执行

# 4. 搜索相关笔记
secbrain search python

# 5. 创建项目
secbrain project create --name "Python 学习计划" --goal "掌握 Python 基础" --tags python

# 6. 建立关联
secbrain link create --source "Inbox/笔记.md" --target "01_Projects/Python学习计划/笔记.md"

# 7. 查询笔记库
secbrain query "如何学习 Python 装饰器？"
```

### 项目管理流程

```bash
# 1. 创建项目
secbrain project create --name "网站开发" --goal "完成个人网站开发" --tags web

# 2. 添加任务
secbrain project update --name "网站开发" --add-task "设计首页"
secbrain project update --name "网站开发" --add-task "开发后端 API"
secbrain project update --name "网站开发" --add-task "部署上线"

# 3. 查看项目
secbrain project list --status active

# 4. 完成后归档
secbrain project update --name "网站开发" --status completed
secbrain project archive --name "网站开发"
```

---

## 目录结构

使用 `sec_brain` 后的目录结构：

```
vault/
├── sec_brain/           # 命令行工具模块
│   ├── core/            # 核心模块
│   ├── ui/              # 界面格式化
│   └── commands/         # 命令实现
├── 01_Projects/        # 项目
├── 02_Areas/           # 领域
├── 03_Resources/        # 资源
│   ├── Books/
│   ├── Articles/
│   ├── Videos/
│   └── Tools/
├── 04_Archives/        # 归档
├── Daily/               # 每日笔记
├── Inbox/               # 快速捕获
├── Templates/           # 笔记模板
└── _config/             # 配置
```

---

## 故障排除

### 模块未找到

```bash
# 确保在工作目录运行
cd /path/to/your/vault
python3 -m sec_brain --help
```

### 权限错误

```bash
# 确保对 vault 目录有写权限
chmod -R u+rw /path/to/vault
```

### 中文显示问题

```bash
# 确保终端支持 UTF-8
export LANG=zh_CN.UTF-8
```

---

## 高级用法

### 批量操作

```bash
# 批量捕获
for idea in "想法1" "想法2" "想法3"; do
    secbrain capture -c "$idea"
done

# 批量搜索
for keyword in "python" "javascript" "docker"; do
    echo "=== 搜索 $keyword ==="
    secbrain search "$keyword"
done
```

### 与 Obsidian 集成

`sec_brain` 创建的笔记符合 Obsidian 格式：
- YAML frontmatter 元数据
- Wikilinks `[[笔记名]]`
- Markdown 标准格式

可以在 Obsidian 中直接打开编辑。

### 定时任务

```bash
# 每日自动创建笔记（添加到 crontab）
0 8 * * * cd /path/to/vault && python3 -m sec_brain daily create

# 每周整理 Inbox
0 9 * * 0 cd /path/to/vault && python3 -m sec_brain organize --confirm
```

---

## 更多资源

- `INSTALLATION.md` - 安装指南
- `_config/README.md` - 命令脚本说明
- `sec_brain.md` - AI 系统提示词
