#!/usr/bin/env python3
"""
分析代码仓库结构，提取关键信息用于生成课程。

Usage:
    python analyze_repo.py <repo_path> [options]

Options:
    --output, -o    输出文件路径（默认：stdout）
    --depth, -d     目录遍历深度（默认：3）
    --language, -l  主要编程语言
"""

import os
import sys
import json
import argparse
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Set


@dataclass
class FileInfo:
    """文件信息"""
    path: str
    name: str
    extension: str
    lines: int
    size: int
    purpose: str = ""  # 推断的文件用途


@dataclass
class DirectoryInfo:
    """目录信息"""
    path: str
    name: str
    files: List[FileInfo]
    subdirectories: List['DirectoryInfo']
    purpose: str = ""  # 推断的目录用途


@dataclass
class RepoAnalysis:
    """仓库分析结果"""
    name: str
    root_path: str
    repo_type: str  # framework, application, tool, tutorial
    primary_language: str
    languages: Dict[str, int]  # 语言 -> 文件数
    total_files: int
    total_lines: int
    entry_points: List[str]  # 入口文件
    core_modules: List[str]  # 核心模块
    key_files: List[FileInfo]  # 关键文件
    architecture: Dict[str, any]  # 架构信息


class RepoAnalyzer:
    """仓库分析器"""

    # 编程语言扩展名映射
    LANGUAGE_EXTENSIONS = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.jsx': 'JavaScript (React)',
        '.tsx': 'TypeScript (React)',
        '.go': 'Go',
        '.rs': 'Rust',
        '.cpp': 'C++',
        '.cc': 'C++',
        '.c': 'C',
        '.h': 'C/C++ Header',
        '.hpp': 'C++ Header',
        '.java': 'Java',
        '.kt': 'Kotlin',
        '.scala': 'Scala',
        '.rb': 'Ruby',
        '.php': 'PHP',
        '.swift': 'Swift',
        '.m': 'Objective-C',
        '.r': 'R',
        '.jl': 'Julia',
        '.ex': 'Elixir',
        '.exs': 'Elixir',
        '.erl': 'Erlang',
        '.hs': 'Haskell',
        '.lua': 'Lua',
        '.sh': 'Shell',
        '.ps1': 'PowerShell',
        '.pl': 'Perl',
    }

    # 目录用途推断规则
    DIRECTORY_PATTERNS = {
        'src|source|lib': '核心源码',
        'test|tests|spec|__tests__': '测试代码',
        'doc|docs|documentation': '文档',
        'example|examples|demo|demos|sample|samples': '示例代码',
        'script|scripts|tool|tools|bin': '脚本工具',
        'config|configuration|conf|settings': '配置文件',
        'asset|assets|static|public|resources': '静态资源',
        'build|dist|target|out|output': '构建输出',
    }

    # 文件用途推断规则
    FILE_PATTERNS = {
        'README|readme|Readme': '项目说明文档',
        'LICENSE|license|LICENSE\.\w+|COPYING': '许可证文件',
        'setup\.py|setup\.cfg|pyproject\.toml|requirements\.txt|Pipfile': 'Python包配置',
        'package\.json|yarn\.lock|package-lock\.json': 'Node.js包配置',
        'Cargo\.toml|Cargo\.lock': 'Rust包配置',
        'go\.mod|go\.sum': 'Go模块配置',
        'Makefile|makefile|CMakeLists\.txt': '构建配置',
        'Dockerfile|docker-compose\.yml': 'Docker配置',
        '\.gitignore|\.gitattributes': 'Git配置',
        '\.github/.*': 'GitHub配置',
    }

    def __init__(self, repo_path: str, max_depth: int = 3):
        self.repo_path = Path(repo_path).resolve()
        self.max_depth = max_depth
        self.files_by_language: Dict[str, List[FileInfo]] = {}
        self.all_files: List[FileInfo] = []

    def analyze(self) -> RepoAnalysis:
        """执行完整的仓库分析"""
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path not found: {self.repo_path}")

        # 扫描文件
        self._scan_files()

        # 分析语言分布
        languages = self._analyze_languages()
        primary_language = max(languages, key=languages.get) if languages else "Unknown"

        # 识别入口点
        entry_points = self._find_entry_points(primary_language)

        # 识别核心模块
        core_modules = self._find_core_modules(primary_language)

        # 确定仓库类型
        repo_type = self._determine_repo_type()

        # 提取关键文件
        key_files = self._identify_key_files(primary_language)

        # 分析架构
        architecture = self._analyze_architecture(primary_language)

        return RepoAnalysis(
            name=self.repo_path.name,
            root_path=str(self.repo_path),
            repo_type=repo_type,
            primary_language=primary_language,
            languages=languages,
            total_files=len(self.all_files),
            total_lines=sum(f.lines for f in self.all_files),
            entry_points=entry_points,
            core_modules=core_modules,
            key_files=key_files,
            architecture=architecture
        )

    def _scan_files(self):
        """扫描仓库中的所有文件"""
        for root, dirs, files in os.walk(self.repo_path):
            # 计算当前深度
            relative_path = Path(root).relative_to(self.repo_path)
            current_depth = len(relative_path.parts) if str(relative_path) != '.' else 0

            if current_depth > self.max_depth:
                dirs[:] = []  # 不再深入
                continue

            # 跳过隐藏目录和常见非源码目录
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in {
                'node_modules', '__pycache__', 'venv', '.venv', 'env', '.env',
                '.git', '.svn', '.hg', 'vendor', 'third_party'
            }]

            for file in files:
                if file.startswith('.'):
                    continue

                file_path = Path(root) / file
                try:
                    stat = file_path.stat()
                    lines = self._count_lines(file_path)

                    ext = file_path.suffix
                    language = self.LANGUAGE_EXTENSIONS.get(ext, 'Other')

                    file_info = FileInfo(
                        path=str(file_path.relative_to(self.repo_path)),
                        name=file,
                        extension=ext,
                        lines=lines,
                        size=stat.st_size,
                        purpose=self._infer_file_purpose(file)
                    )

                    self.all_files.append(file_info)

                    if language not in self.files_by_language:
                        self.files_by_language[language] = []
                    self.files_by_language[language].append(file_info)

                except (OSError, UnicodeDecodeError):
                    continue

    def _count_lines(self, file_path: Path) -> int:
        """统计文件行数"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return sum(1 for _ in f)
        except:
            return 0

    def _analyze_languages(self) -> Dict[str, int]:
        """分析编程语言分布"""
        return {
            lang: len(files)
            for lang, files in self.files_by_language.items()
            if lang != 'Other'
        }

    def _find_entry_points(self, primary_language: str) -> List[str]:
        """查找入口点文件"""
        entry_points = []

        # 根据语言查找入口点
        entry_patterns = {
            'Python': ['__main__.py', 'main.py', 'cli.py', 'app.py', 'manage.py'],
            'JavaScript': ['index.js', 'main.js', 'app.js', 'server.js', 'cli.js'],
            'TypeScript': ['index.ts', 'main.ts', 'app.ts', 'server.ts', 'cli.ts'],
            'Go': ['main.go'],
            'Rust': ['main.rs', 'lib.rs'],
            'Java': ['Main.java', 'Application.java'],
        }

        patterns = entry_patterns.get(primary_language, [])

        for file in self.all_files:
            if file.name in patterns or any(file.path.endswith(p) for p in patterns):
                entry_points.append(file.path)

        # 查找包含特定模式的文件
        for file in self.all_files:
            if file.extension in ['.py', '.js', '.ts', '.go', '.rs']:
                try:
                    full_path = self.repo_path / file.path
                    with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(5000)  # 只读取前5000字符
                        if any(pattern in content for pattern in [
                            'if __name__ == "__main__"',
                            'def main(',
                            'func main(',
                            'public static void main',
                        ]):
                            if file.path not in entry_points:
                                entry_points.append(file.path)
                except:
                    continue

        return entry_points[:10]  # 最多返回10个

    def _find_core_modules(self, primary_language: str) -> List[str]:
        """查找核心模块"""
        core_modules = []

        # 统计目录中的文件数
        dir_counts: Dict[str, int] = {}
        for file in self.all_files:
            if file.extension in ['.py', '.js', '.ts', '.go', '.rs', '.java', '.cpp', '.c']:
                dir_path = str(Path(file.path).parent)
                dir_counts[dir_path] = dir_counts.get(dir_path, 0) + 1

        # 找出文件最多的目录
        sorted_dirs = sorted(dir_counts.items(), key=lambda x: x[1], reverse=True)

        # 过滤出可能的模块目录
        for dir_path, count in sorted_dirs[:10]:
            if dir_path != '.' and count >= 3:
                core_modules.append(dir_path)

        return core_modules

    def _determine_repo_type(self) -> str:
        """确定仓库类型"""
        has_setup = any('setup.py' in f.name or 'pyproject.toml' in f.name
                       for f in self.all_files)
        has_package_json = any('package.json' in f.name for f in self.all_files)
        has_cargo = any('Cargo.toml' in f.name for f in self.all_files)
        has_go_mod = any('go.mod' in f.name for f in self.all_files)

        # 检查是否有tests目录
        has_tests = any('test' in f.path.lower() for f in self.all_files)

        # 检查是否有examples
        has_examples = any('example' in f.path.lower() for f in self.all_files)

        # 检查README内容
        readme_files = [f for f in self.all_files
                       if 'README' in f.name.upper() or 'readme' in f.name.lower()]

        if readme_files:
            try:
                readme_path = self.repo_path / readme_files[0].path
                with open(readme_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(3000).lower()
                    if any(word in content for word in ['framework', 'library', 'package', 'sdk']):
                        return 'framework'
                    elif any(word in content for word in ['cli', 'command line', 'tool', 'utility']):
                        return 'tool'
                    elif any(word in content for word in ['example', 'tutorial', 'demo', 'sample']):
                        return 'tutorial'
            except:
                pass

        if has_examples and not (has_setup or has_package_json or has_cargo):
            return 'tutorial'
        elif has_setup or has_package_json or has_cargo or has_go_mod:
            return 'framework'
        else:
            return 'application'

    def _identify_key_files(self, primary_language: str) -> List[FileInfo]:
        """识别关键文件"""
        key_files = []

        # 根据行数和位置判断重要性
        source_files = [
            f for f in self.all_files
            if f.extension in self.LANGUAGE_EXTENSIONS
        ]

        # 按行数排序
        sorted_files = sorted(source_files, key=lambda x: x.lines, reverse=True)

        # 选择前15个作为关键文件
        for file in sorted_files[:15]:
            # 推断用途
            if 'test' in file.path.lower():
                file.purpose = '测试文件'
            elif 'config' in file.path.lower() or 'settings' in file.path.lower():
                file.purpose = '配置文件'
            elif file.lines > 500:
                file.purpose = '核心实现'
            elif file.lines > 200:
                file.purpose = '重要模块'
            else:
                file.purpose = '辅助模块'
            key_files.append(file)

        return key_files

    def _analyze_architecture(self, primary_language: str) -> Dict:
        """分析架构信息"""
        architecture = {
            'patterns': [],
            'layers': [],
            'dependencies': [],
        }

        # 检测常见架构模式
        patterns_found = set()

        for file in self.all_files:
            if file.extension not in ['.py', '.js', '.ts', '.go', '.rs']:
                continue

            try:
                full_path = self.repo_path / file.path
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(10000)

                    # 检测设计模式
                    if 'class.*Factory' in content or 'factory' in content.lower():
                        patterns_found.add('Factory Pattern')
                    if 'class.*Singleton' in content or 'singleton' in content.lower():
                        patterns_found.add('Singleton Pattern')
                    if 'class.*Observer' in content or 'observer' in content.lower() or 'event' in content.lower():
                        patterns_found.add('Observer Pattern')
                    if 'class.*Adapter' in content or 'adapter' in content.lower():
                        patterns_found.add('Adapter Pattern')
                    if 'class.*Decorator' in content or 'decorator' in content.lower():
                        patterns_found.add('Decorator Pattern')

                    # 检测架构模式
                    if 'router' in content.lower() or 'route' in content.lower():
                        patterns_found.add('MVC/Router Pattern')
                    if 'middleware' in content.lower():
                        patterns_found.add('Middleware Pattern')
                    if 'component' in content.lower():
                        patterns_found.add('Component-Based Architecture')

            except:
                continue

        architecture['patterns'] = list(patterns_found)

        # 分析层级
        for dir_path in set(str(Path(f.path).parent) for f in self.all_files):
            if dir_path == '.':
                continue
            dir_name = Path(dir_path).name.lower()

            if any(x in dir_name for x in ['model', 'entity', 'domain']):
                architecture['layers'].append({'name': dir_path, 'type': '数据层'})
            elif any(x in dir_name for x in ['service', 'logic', 'business']):
                architecture['layers'].append({'name': dir_path, 'type': '业务层'})
            elif any(x in dir_name for x in ['controller', 'handler', 'api', 'view']):
                architecture['layers'].append({'name': dir_path, 'type': '接口层'})
            elif any(x in dir_name for x in ['util', 'helper', 'common']):
                architecture['layers'].append({'name': dir_path, 'type': '工具层'})

        return architecture

    def _infer_file_purpose(self, filename: str) -> str:
        """推断文件用途"""
        for pattern, purpose in self.FILE_PATTERNS.items():
            import re
            if re.search(pattern, filename):
                return purpose
        return ""


def print_analysis(analysis: RepoAnalysis):
    """打印分析结果"""
    print(f"""
{'='*60}
仓库分析结果
{'='*60}

仓库名称: {analysis.name}
仓库类型: {analysis.repo_type}
主要语言: {analysis.primary_language}
文件总数: {analysis.total_files}
代码总行数: {analysis.total_lines:,}

语言分布:
""")

    for lang, count in sorted(analysis.languages.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  - {lang}: {count} 个文件")

    print(f"""
入口点:
""")
    for entry in analysis.entry_points[:5]:
        print(f"  - {entry}")

    print(f"""
核心模块:
""")
    for module in analysis.core_modules[:5]:
        print(f"  - {module}")

    print(f"""
关键文件:
""")
    for file in analysis.key_files[:10]:
        print(f"  - {file.path} ({file.lines} 行) - {file.purpose}")

    if analysis.architecture['patterns']:
        print(f"""
检测到的架构模式:
""")
        for pattern in analysis.architecture['patterns']:
            print(f"  - {pattern}")

    if analysis.architecture['layers']:
        print(f"""
架构层级:
""")
        for layer in analysis.architecture['layers'][:5]:
            print(f"  - {layer['name']}: {layer['type']}")

    print(f"\n{'='*60}")


def main():
    parser = argparse.ArgumentParser(description='分析代码仓库结构')
    parser.add_argument('repo_path', help='仓库路径')
    parser.add_argument('-o', '--output', help='输出文件路径')
    parser.add_argument('-d', '--depth', type=int, default=3, help='目录遍历深度')
    parser.add_argument('-j', '--json', action='store_true', help='输出JSON格式')

    args = parser.parse_args()

    analyzer = RepoAnalyzer(args.repo_path, args.depth)

    try:
        analysis = analyzer.analyze()

        if args.json:
            output = json.dumps(asdict(analysis), indent=2, ensure_ascii=False)
        else:
            # 简单的文本格式输出
            import io
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            print_analysis(analysis)
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"分析结果已保存到: {args.output}")
        else:
            print(output if args.json else "")
            if not args.json:
                print_analysis(analysis)

    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
