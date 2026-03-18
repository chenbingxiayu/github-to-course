# GitHub-to-Course Skill

<p align="center">
  <img src="https://img.shields.io/badge/version-2.0-blue.svg" alt="version">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="license">
</p>

将GitHub仓库或本地代码目录转化为基于**费曼学习法**的结构化教学课程。通过智能分析代码结构、核心模块和实现逻辑，自动生成包含概念讲解、代码导读、实践练习、互动测验和知识检验的完整学习材料。

## 核心特性

- 🤖 **智能内容分析**：自动识别项目类型、提取核心概念、评估复杂度
- 📊 **自适应难度**：根据目标受众调整内容深度（入门/中级/高级）
- 🎯 **个性化课程**：智能拆分课程内容，支持多种学习路径
- 🧪 **互动测验**：自动生成选择题、代码分析题、场景应用题
- ⚡ **可执行代码**：提供可运行的代码示例和验证脚本
- 📈 **学习追踪**：进度检查、知识依赖图谱、完成度统计

## 安装

```bash
# 克隆仓库
git clone https://github.com/chenbingxiayu/github-to-course.git

# 复制skill子目录到Claude Code skills目录（注意：是子目录，不是整个仓库）
cp -r github-to-course/github-to-course ~/.claude/skills/

# 验证安装
ls ~/.claude/skills/github-to-course/SKILL.md
```

> ⚠️ **重要**：必须复制 `github-to-course/github-to-course` 子目录，而不是仓库根目录！

## 使用方法

### 触发词

- `生成课程`
- `仓库教学`
- `学习仓库`
- `repo to course`
- `GitHub教程`
- `代码学习课程`
- `仓库转课程`
- `github course`
- `源码解读`
- `代码教程`

### 示例

**基础使用（自动配置）**：
```
请根据 https://github.com/example/project 生成中文课程
```

**高级配置（完全定制）**：
```yaml
repo_url: "https://github.com/example/project"
output_language: "zh"
target_level: "intermediate"
course_style: "project-based"
lessons_count: 10
include_code: true
include_exercises: true
include_quizzes: true
include_real_cases: true
lesson_duration: "45-60min"
output_format: "markdown"
```

## 目录结构

```
github-to-course/                    # GitHub仓库根目录
├── README.md                        # 本文件（用户指南）
└── github-to-course/                # Skill子目录
    ├── SKILL.md                     # Skill定义文件
    ├── assets/                      # 资源文件
    ├── references/                  # 参考文档
    └── scripts/                     # 脚本文件
```

## 工作流程

1. **智能内容分析**：检测项目类型、提取核心内容、识别关键概念
2. **智能课程拆分**：基于内容复杂度自动计算课程数量
3. **自适应内容生成**：根据目标受众调整内容深度
4. **课程内容生成**：生成每节课的完整内容（概念讲解、实践练习、代码示例、互动测验）
5. **增强功能生成**：生成测验、可执行代码、实战项目
6. **学习路径优化**：提供快速/标准/深度学习方案

## 课程输出结构

```
{course_name}/
├── README.md                    # 课程总览
├── learning-path.md             # 学习路径建议
├── lesson-01-{title}.md         # 第1节
├── lesson-02-{title}.md         # 第2节
├── ...
├── exercises/                   # 练习代码
├── solutions/                   # 参考答案
├── projects/                    # 实战项目
└── resources/                   # 额外资源
```

## 支持的编程语言

| 语言 | 重点关注 |
|------|----------|
| Python | 模块设计、装饰器、上下文管理器、类型注解 |
| JavaScript/TypeScript | 异步模式、模块系统、框架特性、类型系统 |
| Go | 接口设计、并发模式、错误处理、包组织 |
| Rust | 所有权系统、生命周期、Trait、错误处理 |
| C++ | 内存管理、模板、RAII、性能优化 |
| Java | 面向对象设计、Spring生态、构建工具 |

## 相关Skill

- [paper-reader](https://github.com/chenbingxiayu/paper-reader) - 阅读和理解学术论文
- [doc-coauthoring](https://github.com/chenbingxiayu/doc-coauthoring) - 协作编写文档
- [skill-creator](https://github.com/chenbingxiayu/skill-creator) - 创建和优化Skill

## 许可证

MIT License

---

*本Skill基于费曼学习法设计，祝你使用愉快！*
