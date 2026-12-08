# NLP Document Retrieval · 文献检索方案对比

同一个问题——**给定关键词，从文献库里找出最相关的文档**——我先后试了 6 种实现。这个仓库保留了完整的过程，包括走不通的方案。

当时的目标是为一个研学项目做文献检索工具：手上有几十篇 doc/docx 文献，希望能像搜索引擎一样按语义找出相关篇目。

---

## 六种方案

| 文件 | 思路 | 结果 |
|---|---|---|
| `src/preprocess.py` | Word `.doc` → `.docx` → `.txt` 预处理管线（调用本机 Word COM） | ✅ 可用 |
| `src/tfidf_search.py` | NLTK 分词/词干化/去停用词 + TF-IDF + 余弦相似度 | ✅ **可用，推荐的基线** |
| `src/linear_scorer_attempt.py` | 同上分词，但用 `nn.Linear(词表大小, 文档数)` 打分 | ❌ 见下 |
| `src/gpt2_tfidf_search.py` | 加载 GPT-2，但最终仍走 TF-IDF | ⚠️ 半成品，GPT-2 白加载了 |
| `src/gpt2_linear_attempt.py` | 取 GPT-2 CLS 向量，再用线性层打分 | ❌ 见下 |
| `src/knowledge_graph_search.py` | ownthink 知识图谱实体扩展 + TF-IDF 检索 | ⚠️ 依赖 2 GB 图谱 CSV |

### 两条走不通的路，以及为什么

**线性层打分为什么不行。** 我当时的想法是"让网络自己学一个打分函数"。但实现成了：

```python
query_vector = query_embedding.repeat(len(documents), 1)   # 同一行复制 N 份
scores = nn.Linear(input_size, N)(query_vector)            # 输出 N 个分数
```

把一个向量复制 N 份喂进线性层，每一维输出都是**输入的同一个加权和**——和文档毫无关系，也和 query 无关，纯粹是参数的偏置。它永远输出同一组分数。

**词表索引错位。** `linear_scorer_attempt.py` 里 `query_vector` 的长度是词表大小，却拿文档下标 `i` 去索引，维度根本对不上，跑不通。

这两次失败促成了 `tfidf_search.py`——**先跑通一个能解释的基线，再谈花哨的模型**。

### 遗留问题

- GPT-2 方案应该用文档向量与 query 向量做**余弦相似度**，而不是塞进线性层。这部分没做完。
- 没有评测集，无法量化哪个方案更好。要做的话：人工标注 20 条 query 的相关文档，算 Recall@k 和 MRR。

---

## 数据

示例文档在 `Files/`（三篇童话 + 一份测试 docx），用来跑通流程。

**知识图谱方案需要额外数据**（未随仓库提供，约 2 GB）：

- ownthink 中文知识图谱：https://www.ownthink.com/
- 下载后把 CSV 放到 `./ownthink_knowledge_graph.csv`

---

## 运行

```bash
pip install -r requirements.txt

# 推荐从基线开始
python src/tfidf_search.py
# 输入关键词，按相似度从高到低输出文档

# 预处理：把 doc/docx 转成 txt（需要本机装 Word）
python src/preprocess.py
```

`preprocess.py` 用了 `win32com.client` 调 Word，**只有 Windows 能跑**；其他平台可以换成 LibreOffice 的 `soffice --convert-to docx`。

---

## 目录

```
├── src/
│   ├── preprocess.py               文档格式转换与检索工具
│   ├── tfidf_search.py             TF-IDF 基线（推荐）
│   ├── linear_scorer_attempt.py    失败尝试 1
│   ├── gpt2_linear_attempt.py      失败尝试 2
│   ├── gpt2_tfidf_search.py        GPT-2 半成品
│   └── knowledge_graph_search.py   知识图谱增强
└── Files/                          示例文档
```

---

## 许可证

MIT
