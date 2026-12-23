# Graph Narrative Agent 使用指南

适合把密集的 AI 回答、非线性长文或原始 Lean 证明讲清楚。先读原文并锁定问题，将需要同时成立的分支和关键推导串成自足主文，读者追问时才展开。

## 选择入口

- 需要独立原文核查、可审计的消息或盲读评测，用这个仓库根目录下的 Python 控制器。它不读取任何 skill。
- 希望在一次对话里直接写出讲解，复制整个 [graph-narrative-v2](skills/graph-narrative-v2) 到宿主的 skills 目录。它包含自己的参考文件，不读仓库里的代码。默认用提问的语言回答。旧版可以并存。

## 先试离线演示

在仓库根目录使用 Python 3.10 或更高版本。这一条命令只回放内置英文样例的固定输出，不用模型。

```sh
python -m gn_agent run examples/queue.md --question "Should we roll out the queue?" --out runs/demo --adapter examples/replay.py
```

打开 `runs/demo/guide.md`。图由控制器按段落和依赖生成。`graph.json` 保留更细的原文锚点和评分动作，不会送给盲读者。

## 实际使用

已有可用的 Codex CLI 时，准备 UTF-8 文本，每次指定新目录。加上 `--codex` 会把材料交给你配置的模型并产生调用成本。整篇材料和输出需在模型上下文内。

```sh
python -m gn_agent run article.md --question "原文的结论成立需要哪些条件？请按原路线讲清楚。" --reader "有基础但没读过原文的研究生" --out runs/guide --codex
python -m gn_agent expand runs/guide --section 2 --ask "这里为什么可以交换求和顺序？" --out runs/answer --codex
python -m gn_agent evaluate runs/guide --out runs/eval --codex
```

按实际讲解调整节号和问题。主文、补答、评测分别保存在各自目录。评测可加 `--retelling reader.txt`，用你收集的一份复述替代模拟读者。分开看讲解依据、读者复述、两者共同通过的动作。图表给全了，不等于读者已经理解。

不指定模型时，流程会写出下一张角色任务单后暂停。按[英文说明](README.md#no-model-configured)手动交接，或通过自有 Python 适配器自动执行。一次修复后仍不通过就停止，不能无休止地重跑。实验文件和旧 skill 都不是运行依赖。

[输入契约与 Lean 限制](docs/architecture.md) · [18 轮证据和取舍](docs/evidence.md) · [新 skill 入口](skills/graph-narrative-v2/SKILL.md)
