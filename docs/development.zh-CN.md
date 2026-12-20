# 开发

**简体中文** · [English](development.md)

本仓库明确区分 Skill 运行规则、当前评测、历史证据和项目展示材料。任何改动都不能模糊这些边界。

## 仓库布局

| 路径 | 职责 |
| --- | --- |
| [`.claude-plugin/`](../.claude-plugin/) | Claude Code Plugin 元数据与 GitHub 插件市场配置 |
| [`skills/deslop/`](../skills/deslop/) | 可独立使用的完整 Skill 运行时文件 |
| [`docs/`](./) | 面向用户和贡献者的使用、设计、证据与开发文档 |
| [`evals/dev-v2-focused/`](../evals/dev-v2-focused/) | 当前专项开发评测及其评分程序 |
| [`evals/dev-v3-evidence-edges/`](../evals/dev-v3-evidence-edges/) | 关于可达性、hermeticity、权威输入和 schema 边界的后续草案 |
| [`evals/runtime-controls/`](../evals/runtime-controls/) | 与清理质量分数分离的授权和宿主运行时控制案例 |
| [`evals/release-smoke/`](../evals/release-smoke/) | 明确记录限制、绑定具体版本的小型前向测试 |
| [`evals/real-world/`](../evals/real-world/) | 经人工复核并冻结留档的真实项目证据 |
| [`evals/archive/`](../evals/archive/) | 已退役的评测材料与历史诊断结果 |
| [`scripts/`](../scripts/) | 评测集校验、评测框架适配与结果导出工具 |
| [`assets/`](../assets/) | 用于项目展示的轻量资源 |
| [`.github/workflows/validate.yml`](../.github/workflows/validate.yml) | 与 CI 相同的仓库检查流程 |

## 变更边界

以下几部分应当分别维护：

- **运行时 Skill：** 供 Agent 执行的规则和参考资料。只改文档时，通常应保证这里逐字节不变。
- **当前评测：** 包括测试样例、清单、评分程序、校准样本、阈值和结果。项目展示方面的修改不能改变评测含义。
- **真实项目输入：** 公开源码树的精确副本。已冻结的快照绝不能顺手格式化、升级或清理。
- **参考证据：** 包括补丁和人工审核结论。评测期间必须对 Agent 隐藏，只有为了纠正客观的归档错误才可修改。
- **项目文档：** 负责解释和导航。可以概括其他部分，但必须链接到权威详情，不能另写一套相互冲突的规则。

## 验证

在仓库根目录运行以下命令，执行与 CI 相同的检查：

```bash
python3 scripts/validate_focused_corpus.py
python3 scripts/validate_evidence_edges_corpus.py

uv run --with agent-skill-eval==0.7.0 \
  python scripts/run_agent_skill_eval.py self-test \
  --skill skills/deslop \
  --evals evals/dev-v2-focused/evals.json

uv run --with agent-skill-eval==0.7.0 \
  python scripts/run_agent_skill_eval.py validate \
  evals/dev-v2-focused/evals.json

uv run --with agent-skill-eval==0.7.0 \
  python scripts/run_agent_skill_eval.py validate \
  evals/dev-v2-focused/mini-evals.json

uv run --with agent-skill-eval==0.7.0 \
  python scripts/run_agent_skill_eval.py validate \
  evals/dev-v3-evidence-edges/evals.json

uv run --with agent-skill-eval==0.7.0 \
  python scripts/run_agent_skill_eval.py validate \
  evals/runtime-controls/evals.json
```

已退役的归档材料有单独的可选校验程序：

```bash
python3 scripts/validate_dev_v1_archive.py
```

这些命令检查目录结构，以及各校准样本是否呈现预期的通过或失败结果。它们不会实际运行 GPT 基准评测，也不能证明模型质量。

`validate` 还会打印 strict eval-design 警告。[`evals/runtime-controls/`](../evals/runtime-controls/) 已经把这些警告全部回应。计分语料则是刻意保留它们的：`dev-v2-focused` 冻结在不可变的基准标签上，而它和 `dev-v3-evidence-edges` 都强制调用 Skill，并通过运行后的隐藏评分程序判定，而不是靠 manifest 里的断言。在这两者中增加自然触发或负向控制案例，会改变已发布结果所测量的内容，因此不要在那里消除这些警告。

Claude Code 的发布配置需要另外使用其自带校验器检查：

```bash
claude plugin validate . --strict
```

如果要对命名空间命令做一次基本运行测试，可用 `claude --plugin-dir .` 加载本地仓库，再调用 `/deslop:deslop audit`。这一步会实际调用 Claude，不属于离线 CI 检查。

## 文档检查

对于仅涉及文档的变更：

1. 按 GitHub 兼容的 Markdown 渲染效果检查每个改动过的文件；
2. 从文档所在位置出发，验证本地链接和图片路径；
3. 确认动态徽章对应真实存在的工作流或仓库事实；
4. 确保 SVG 文件内容自包含、没有脚本，也不嵌入远程资源；
5. 搜索已经失效的路径，以及重复出现、可能彼此不一致的标准命令；
6. 检查文字是否暗示官方背书、使用不受控的对比，或作出没有证据的性能声明；
7. 修改发布指南时，同时校验 Claude Plugin 与插件市场元数据；
8. 对比改动前后受保护目录的 Git 树对象 ID。

不要只为了检查文档展示效果就引入一套庞大的 Markdown 工具；有针对性的本地链接检查已经足够。

## 编写公开审查样例

给[审查指南](../skills/deslop/references/review.md)增加样例时，先提炼读者需要学会的判断，再虚构新的场景、输入、调用关系和反例。只替换项目名仍可能保留可辨认的事件经过。检查全部差异和新增文件，排查独特标识、路径、链接、数值和复制的日志。明确标注虚构样例，与实测证据分开。

## 贡献证据

最有价值的评测案例应当具备：

- 一个证据链已经查清的删除目标；
- 一个与之相近、但正确结论是保留的对照案例；
- 一套独立判断程序行为的标准；
- 一个会破坏行为的错误改法，或其他能证明“必须保留”检查确有意义的证据；
- 条件允许时，再提供一种不同但同样有效的清理方案；
- 评分不依赖某个历史补丁的具体代码结构。

如果当前项目中的可疑代码还缺少调用方、历史记录或约定方面的证据，就只能先放进审计候选列表，不能直接加入计分评测集。只有某种问题反复出现，而且误报边界已经弄清楚后，才应考虑新增 Skill 规则。

## 添加真实项目案例

请遵循[真实项目试用](field-trials.zh-CN.md)指南。使用 Git 自带机制准确导出公开源码树，严格分开 `input/` 与 `reference/`，记录人工决定保留的内容，并确认私有文件从未进入材料来源。提交真实项目案例时，不能暗中改变 Skill 运行规则或当前评测标准。

## 发布就绪条件

项目从 v0.1.0 起按语义化版本发布。`0.x` 版本已经可以使用，但仍在持续演进。带附注的 Git 标签一经发布便不再移动，用来唯一标识一个发布版本。发布 manifest 中的版本号必须与 Git 标签一致，只是不带开头的 `v`；0.4.0 manifest 对应标签 `v0.4.0`。Claude Code 以 manifest 版本号判断更新，所以每次修改 Plugin 内容都必须提升版本号，并把 marketplace pin 移到新发布。在给发布提交打标签之前，就要把 marketplace 源写成显式的 `url` 加 `ref` 形式；`github` 简写会继承用户本地的 Git 传输方式。标签创建后，`main` 上的目录可以再加入该发布的精确提交 SHA，而不修改标签中的 Plugin payload。基准评测自身的修订标签与项目发布版本彼此独立。

在面向公众的发布提交之前：

- 运行与 CI 相同的检查；
- 对照改动前的 Git 树对象 ID，确认 `skills/`、当前评测和冻结输入没有意外变化；
- 检查完整 diff 和仓库状态；
- 对照 Codex 与 Claude Code 的最新官方文档，确认安装说明仍然准确；
- 没有明确标准和证据时，不要声称项目稳定、已被广泛采用、精确率很高或经过生产验证；
- 确保所有发布元数据与计划发布的 Git 标签一致。

不要从基准评测标签推断项目版本，也不要移动已经发布的版本标签。

## 发布方式兼容性说明

统一使用的 [`skills/deslop/`](../skills/deslop/) 目录遵循通用标准，各运行平台加载的都是完全相同的内容。Codex 可以从 `.agents/skills` 把它加载为独立 Skill；Claude Code 可以从 `.claude/skills` 加载同一目录，也可以通过本仓库的 Claude Plugin 加载。OpenAI 专用的 [`agents/openai.yaml`](../skills/deslop/agents/openai.yaml) 负责 Codex 界面元数据，并要求用户明确调用该 Skill；Claude Code 会忽略这个文件。

Claude Code 的发布配置位于 [`.claude-plugin/plugin.json`](../.claude-plugin/plugin.json) 和 [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json)。仓库根目录就是 Plugin 根目录，因此 Claude 会按默认规则扫描 `skills/<name>/SKILL.md`，并提供标准的命名空间命令 `/deslop:deslop`。0.4.0 manifest 与 marketplace 的明确 HTTPS Git source 对应固定标签 `v0.4.0`。标签存在后，`main` 目录可额外固定到其精确提交 SHA。0.3.3 补充清理判断示例，并将开发语料整理为 draft4；离线检查通过不等于模型效果提升。

v0.4.0 不包含 Codex Plugin 打包。在早期 Codex CLI 0.149.1 实验中，Plugin Creator 接受了一份配置 `skills: "./skills/"` 的临时纯 Skills manifest；本地发现、安装和缓存创建也成功，但新的 app-server 没有注册缓存中的 `deslop` Skill。OpenAI 当前的 [Codex Skills 文档](https://developers.openai.com/codex/skills/)已经支持通过 Plugin 分发 Skill，因此旧结果只描述当时测试的宿主，不能视为当前平台限制。若要加入 Codex Plugin，需要针对当前宿主另行验证并作为独立发布变更处理；Claude 专用的 `.claude-plugin/` 元数据不能替代它。

## 0.3.4 补充验证

[发布说明](0.3.4.zh-CN.md) 记录运行时边界和发布状态。除既有检查外，运行 `scripts/validate_persistence_corpus.py`、`scripts/validate_grader_revision.py`、`evals/dev-v4-transfer/held_back/validate_transfer.py`、`evals/grader-revisions/transfer-existing-v0-v1/probe.py --calibrate`、`evals/grader-revisions/persistence-legacy-integrity-v1/probe.py --calibrate`，并验证两个新 manifest。版本 0 探针记录对照期间发现的独立补充证据。原始结果与校准详细输出放在 checkout 外。

## 0.3.5 测试精简样本

在上述检查之外，运行下列两项检查。评测候选输出时还需单独[运行探针并审阅改动](../evals/dev-v5-test-signal/README.zh-CN.md)。

```bash
python3 evals/dev-v5-test-signal/held_back/probe.py
uv run --with agent-skill-eval==0.7.0 python scripts/run_agent_skill_eval.py validate evals/dev-v5-test-signal/evals.json
```
