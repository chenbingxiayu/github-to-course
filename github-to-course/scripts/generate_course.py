#!/usr/bin/env python3
"""
生成基于费曼学习法的结构化课程。

Usage:
    python generate_course.py --analysis <analysis_json> --output <output_dir> [options]

Options:
    --analysis, -a    仓库分析结果JSON文件
    --output, -o      输出目录
    --title, -t       课程标题
    --lessons, -l     课程数量（默认：4）
    --audience, -u    目标受众（beginner/intermediate/advanced）
"""

import os
import sys
import json
import argparse
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Lesson:
    """课程章节"""
    number: int
    title: str
    concepts: List[str]
    files_to_cover: List[str]
    learning_objectives: List[str]
    estimated_time: str


@dataclass
class Course:
    """课程结构"""
    title: str
    subtitle: str
    description: str
    repo_name: str
    repo_url: str
    primary_language: str
    audience: str
    lessons: List[Lesson]
    created_at: str


class CourseGenerator:
    """课程生成器"""

    # 语言特定的学习重点
    LANGUAGE_FOCUS = {
        'Python': {
            'patterns': ['装饰器', '上下文管理器', '鸭子类型', '生成器'],
            'topics': ['模块组织', '类型注解', '异步编程', '元类'],
        },
        'JavaScript': {
            'patterns': ['原型链', '闭包', 'Promise', '事件循环'],
            'topics': ['模块化', '异步模式', '函数式编程', '原型继承'],
        },
        'TypeScript': {
            'patterns': ['类型系统', '泛型', '装饰器', '接口'],
            'topics': ['类型推断', '高级类型', '命名空间', '声明合并'],
        },
        'Go': {
            'patterns': ['接口', 'Goroutine', 'Channel', '错误处理'],
            'topics': ['包管理', '并发模式', '内存布局', '反射'],
        },
        'Rust': {
            'patterns': ['所有权', '生命周期', 'Trait', '模式匹配'],
            'topics': ['借用检查器', '并发安全', '宏系统', '零成本抽象'],
        },
        'C++': {
            'patterns': ['RAII', '模板', '虚函数', '智能指针'],
            'topics': ['内存管理', 'STL', '移动语义', '并发编程'],
        },
    }

    # 课程结构模板
    COURSE_STRUCTURES = {
        'framework': [
            {'title': '入门与概述', 'focus': '项目背景、核心概念、环境搭建'},
            {'title': '核心架构', 'focus': '整体设计、模块关系、数据流'},
            {'title': '关键实现', 'focus': '核心算法、设计模式、优化技巧'},
            {'title': '扩展与应用', 'focus': '插件机制、最佳实践、实战案例'},
        ],
        'application': [
            {'title': '项目概览', 'focus': '功能介绍、技术栈、项目结构'},
            {'title': '业务逻辑', 'focus': '核心功能、业务流程、状态管理'},
            {'title': '技术实现', 'focus': '关键模块、数据处理、外部集成'},
            {'title': '部署与优化', 'focus': '性能优化、部署配置、监控维护'},
        ],
        'tool': [
            {'title': '工具介绍', 'focus': '功能概述、使用场景、安装配置'},
            {'title': '命令系统', 'focus': '命令设计、参数解析、执行流程'},
            {'title': '核心功能', 'focus': '算法实现、数据处理、输出格式化'},
            {'title': '扩展开发', 'focus': '插件系统、API使用、二次开发'},
        ],
        'tutorial': [
            {'title': '基础概念', 'focus': '基本原理、核心术语、简单示例'},
            {'title': '进阶用法', 'focus': '常用模式、最佳实践、典型场景'},
            {'title': '深入理解', 'focus': '实现原理、源码分析、性能考量'},
            {'title': '综合实战', 'focus': '完整项目、问题解决、技巧总结'},
        ],
    }

    def __init__(self, analysis_data: Dict, audience: str = 'intermediate'):
        self.analysis = analysis_data
        self.audience = audience
        self.language = analysis_data.get('primary_language', 'Python')
        self.repo_type = analysis_data.get('repo_type', 'framework')

    def generate(self, num_lessons: int = 4) -> Course:
        """生成完整课程"""
        repo_name = self.analysis['name']

        # 生成课程标题
        title = f"{repo_name} 源码解析"
        subtitle = f"基于费曼学习法的 {self.language} 项目深度学习"

        # 生成描述
        description = self._generate_description()

        # 生成课程章节
        lessons = self._generate_lessons(num_lessons)

        return Course(
            title=title,
            subtitle=subtitle,
            description=description,
            repo_name=repo_name,
            repo_url=self.analysis.get('root_path', ''),
            primary_language=self.language,
            audience=self.audience,
            lessons=lessons,
            created_at=datetime.now().strftime('%Y-%m-%d')
        )

    def _generate_description(self) -> str:
        """生成课程描述"""
        repo_type_desc = {
            'framework': '框架/库',
            'application': '应用程序',
            'tool': '工具/CLI',
            'tutorial': '示例/教程',
        }

        type_name = repo_type_desc.get(self.repo_type, '项目')

        return f"""本课程深入解析 {self.analysis['name']} 这一{type_name}的源码实现。

通过**费曼学习法**，我们将从概念讲解、代码导读、实践练习到知识检验，
全方位理解这个项目的设计思想、架构模式和实现细节。

**学完本课程，你将能够：**
- 理解 {self.analysis['name']} 的核心架构和设计决策
- 掌握 {self.language} 在实际项目中的最佳实践
- 学会分析和学习优秀开源项目的方法论
- 能够将所学应用到自己的项目中
"""

    def _generate_lessons(self, num_lessons: int) -> List[Lesson]:
        """生成课程章节"""
        lessons = []

        # 获取课程结构模板
        structure_template = self.COURSE_STRUCTURES.get(
            self.repo_type,
            self.COURSE_STRUCTURES['framework']
        )

        # 获取语言特定的关注点
        language_focus = self.LANGUAGE_FOCUS.get(self.language, {
            'patterns': ['设计模式', '核心算法'],
            'topics': ['架构设计', '最佳实践'],
        })

        # 获取关键文件
        key_files = [f['path'] for f in self.analysis.get('key_files', [])[:10]]

        for i in range(min(num_lessons, len(structure_template))):
            template = structure_template[i]

            # 为每节课选择相关的文件
            files_for_lesson = self._select_files_for_lesson(i, key_files, num_lessons)

            # 生成学习目标
            objectives = self._generate_objectives(i, language_focus)

            # 估计学习时间
            time_estimate = self._estimate_time(i)

            lesson = Lesson(
                number=i + 1,
                title=template['title'],
                concepts=template['focus'].split('、'),
                files_to_cover=files_for_lesson,
                learning_objectives=objectives,
                estimated_time=time_estimate
            )
            lessons.append(lesson)

        return lessons

    def _select_files_for_lesson(self, lesson_index: int, key_files: List[str], total_lessons: int) -> List[str]:
        """为每节课选择相关的文件"""
        if not key_files:
            return []

        # 根据课程阶段选择文件
        files_per_lesson = max(1, len(key_files) // total_lessons)
        start_idx = lesson_index * files_per_lesson
        end_idx = start_idx + files_per_lesson

        # 最后一节课包含剩余的所有文件
        if lesson_index == total_lessons - 1:
            return key_files[start_idx:]

        return key_files[start_idx:end_idx]

    def _generate_objectives(self, lesson_index: int, language_focus: Dict) -> List[str]:
        """生成学习目标"""
        base_objectives = {
            0: [
                '理解项目的整体设计目标和使用场景',
                '掌握项目的目录结构和模块划分',
                '能够成功搭建开发环境并运行项目',
            ],
            1: [
                '理解核心架构的设计决策',
                '掌握关键模块之间的交互方式',
                '能够绘制系统架构图',
            ],
            2: [
                '深入理解核心算法的实现细节',
                '掌握关键设计模式的应用',
                '能够分析和优化代码性能',
            ],
            3: [
                '掌握项目的扩展和定制方法',
                '能够独立完成实战项目',
                '具备分析类似项目的能力',
            ],
        }

        objectives = base_objectives.get(lesson_index, ['掌握相关概念和实践']).copy()

        # 根据语言添加特定目标
        if lesson_index > 0 and language_focus.get('patterns'):
            pattern = language_focus['patterns'][lesson_index % len(language_focus['patterns'])]
            objectives.append(f'掌握{pattern}的实现和应用')

        return objectives

    def _estimate_time(self, lesson_index: int) -> str:
        """估计学习时间"""
        base_times = ['30-40分钟', '45-60分钟', '60-90分钟', '90-120分钟']

        if self.audience == 'beginner':
            # 初学者需要更多时间
            multipliers = [1.5, 1.5, 1.3, 1.2]
        elif self.audience == 'advanced':
            # 高级学习者需要较少时间
            multipliers = [0.8, 0.9, 1.0, 1.1]
        else:
            multipliers = [1.0, 1.0, 1.0, 1.0]

        base = base_times[lesson_index % len(base_times)]

        # 简化处理，直接返回基础时间
        return base

    def generate_lesson_content(self, lesson: Lesson) -> str:
        """生成单课内容"""
        content = f"""# 第{lesson.number}课：{lesson.title}

## 学习目标

完成本课后，你将能够：

"""
        for obj in lesson.learning_objectives:
            content += f"- [ ] {obj}\n"

        content += f"""
**预计学习时间**：{lesson.estimated_time}

---

## 第一部分：概念讲解（Concept）

### 一句话概括

本课我们将学习{lesson.title}，理解{lesson.concepts[0] if lesson.concepts else '核心概念'}。

### 核心概念

"""

        for concept in lesson.concepts:
            content += f"""#### {concept}

**是什么**：
[在这里解释{concept}的定义和基本功能]

**为什么**：
[解释为什么需要{concept}，它解决了什么问题]

**类比理解**：
想象[用一个日常事物类比]，{concept}就像[类比解释]。

---

"""

        content += """## 第二部分：代码导读（Code Walkthrough）

### 相关文件

"""

        for file_path in lesson.files_to_cover[:5]:
            content += f"- `{file_path}`\n"

        content += """
### 代码解析

#### 关键实现

**文件**：`[主要文件路径]`

```[语言]
[代码片段]
```

**解析**：
1. **第X行**：[代码作用]
   - [设计意图]
   - [注意事项]

2. **第Y行**：[代码作用]
   - [设计意图]

### 架构视角

```
[架构图描述]
```

---

## 第三部分：实践练习（Practice）

### 练习1：基础任务

**任务**：[具体任务描述]

**步骤**：
1. [步骤1]
2. [步骤2]
3. [步骤3]

**验证**：[如何确认完成]

---

### 练习2：思考挑战

**问题**：[开放性问题]

<details>
<summary>提示与答案</summary>

**提示**：
- [提示1]
- [提示2]

**答案**：[答案解析]

</details>

---

## 第四部分：知识检验（Knowledge Check）

### 自检问题

#### 问题1

[理解性问题]

<details>
<summary>答案</summary>

[答案和解析]

</details>

---

#### 问题2

[应用性问题]

<details>
<summary>答案</summary>

[答案和解析]

</details>

---

### 快速回顾

用自己的话回答：
1. 本课的核心概念是什么？
2. 代码是如何实现的？
3. 你能想到哪些应用场景？

---

## 课后作业

1. [作业1：实践类]
2. [作业2：思考类]
3. [作业3：拓展类]

---

*第{lesson.number}课完*
"""

        return content

    def generate_index_content(self, course: Course) -> str:
        """生成课程索引"""
        content = f"""# {course.title}

> {course.subtitle}

---

## 课程概述

{course.description}

### 适用人群

- **初学者**：[学习建议]
- **中级开发者**：[学习建议]
- **高级开发者**：[学习建议]

### 前置知识

- [{course.primary_language}基础]([学习资源链接])
- [相关概念1]
- [相关概念2]

---

## 课程大纲

"""

        for lesson in course.lessons:
            content += f"""### 第{lesson.number}课：{lesson.title}

**核心内容**：{'、'.join(lesson.concepts)}

**涉及文件**：
"""
            for f in lesson.files_to_cover[:3]:
                content += f"- `{f}`\n"

            content += f"""
**学习目标**：
"""
            for obj in lesson.learning_objectives:
                content += f"- {obj}\n"

            content += f"\n**预计时间**：{lesson.estimated_time}\n\n---\n\n"

        content += """## 学习方法

本课程采用**费曼学习法**，每节课包含四个部分：

1. **概念讲解**：用简单语言解释核心概念
2. **代码导读**：深入源码理解实现细节
3. **实践练习**：动手操作巩固知识
4. **知识检验**：自检问题验证理解

建议学习流程：
- 📖 预习：5分钟浏览课程目标
- 🎯 学习：按顺序完成四个部分
- ✏️ 实践：完成课后练习
- 🔄 复习：用自己的话复述要点

---

## 课程资源

- [源码仓库]({repo_url})
- [示例代码](./examples/)
- [练习答案](./solutions/)

---

*本课程生成于 {datetime.now().strftime('%Y年%m月%d日')}*
"""

        return content


def save_course(course: Course, output_dir: str, generator: CourseGenerator):
    """保存课程文件"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 保存索引文件
    index_content = generator.generate_index_content(course)
    with open(output_path / 'README.md', 'w', encoding='utf-8') as f:
        f.write(index_content)
    print(f"✓ 生成索引: {output_path / 'README.md'}")

    # 保存每课内容
    for lesson in course.lessons:
        lesson_content = generator.generate_lesson_content(lesson)
        filename = f"lesson-{lesson.number:02d}-{lesson.title.lower().replace(' ', '-')}.md"
        with open(output_path / filename, 'w', encoding='utf-8') as f:
            f.write(lesson_content)
        print(f"✓ 生成第{lesson.number}课: {output_path / filename}")

    # 保存课程元数据
    course_data = {
        'title': course.title,
        'subtitle': course.subtitle,
        'description': course.description,
        'repo_name': course.repo_name,
        'primary_language': course.primary_language,
        'audience': course.audience,
        'created_at': course.created_at,
        'lessons': [
            {
                'number': l.number,
                'title': l.title,
                'concepts': l.concepts,
                'files_to_cover': l.files_to_cover,
                'learning_objectives': l.learning_objectives,
                'estimated_time': l.estimated_time,
            }
            for l in course.lessons
        ]
    }

    with open(output_path / 'course.json', 'w', encoding='utf-8') as f:
        json.dump(course_data, f, indent=2, ensure_ascii=False)
    print(f"✓ 生成元数据: {output_path / 'course.json'}")


def main():
    parser = argparse.ArgumentParser(description='生成结构化课程')
    parser.add_argument('-a', '--analysis', required=True, help='分析结果JSON文件')
    parser.add_argument('-o', '--output', required=True, help='输出目录')
    parser.add_argument('-t', '--title', help='课程标题')
    parser.add_argument('-l', '--lessons', type=int, default=4, help='课程数量')
    parser.add_argument('-u', '--audience', default='intermediate',
                       choices=['beginner', 'intermediate', 'advanced'],
                       help='目标受众')

    args = parser.parse_args()

    # 读取分析结果
    try:
        with open(args.analysis, 'r', encoding='utf-8') as f:
            analysis_data = json.load(f)
    except Exception as e:
        print(f"读取分析文件失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 生成课程
    generator = CourseGenerator(analysis_data, args.audience)
    course = generator.generate(args.lessons)

    if args.title:
        course.title = args.title

    # 保存课程
    save_course(course, args.output, generator)

    print(f"\n课程生成完成！")
    print(f"  输出目录: {Path(args.output).resolve()}")
    print(f"  课程标题: {course.title}")
    print(f"  课程数量: {len(course.lessons)}课")


if __name__ == '__main__':
    main()
