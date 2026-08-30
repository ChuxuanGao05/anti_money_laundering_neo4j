# 基于 Neo4j 图数据库的资金流向穿透式风控系统

> **项目类型**: 大数据 + 图计算 + 金融风控  
> **开发环境**: CentOS 7 虚拟机 (VMware/VirtualBox)  
> **技术栈**: Neo4j, Cypher, Python 3, Java 11  

---

## 📌 项目简介

本项目针对传统反洗钱（AML）系统难以识别复杂关联账户的痛点，利用 **Neo4j 图数据库** 构建资金流向网络，通过 **图算法** 实现对隐蔽洗钱环路和异常资金聚集地的实时挖掘与预警。

---

## 🏗️ 项目架构

```
┌─────────────────────────────────────────────────────────────┐
│                      CentOS 7 虚拟机                         │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐ │
│  │  Python  │   │  Neo4j   │   │  Cypher  │   │  Java 11 │ │
│  │ 数据生成 │──▶│ 图数据库 │◀──│ 图查询   │   │ 运行环境 │ │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘ │
│        │              │              │                      │
│        ▼              ▼              ▼                      │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              反洗钱风控分析引擎                        │  │
│  │  • 环路检测 (Cycle Detection)                         │  │
│  │  • 资金枢纽识别 (Degree Centrality)                   │  │
│  │  • 穿透式查询 (Path Traversal)                        │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 📂 项目结构

```
反洗钱风控项目/
├── README.md                        # 项目总览（本文件）
├── graph.png                        # Neo4j 可视化截图
├── docs/
│   ├── vm_setup_guide.md            # 虚拟机环境搭建指南
│   ├── operation_logs.md            # 操作日志与问题解决记录
│   └── technical_highlights.md      # 项目技术亮点
└── src/
    ├── generate_data.py             # 模拟交易数据生成脚本
    ├── load_data.cypher             # Neo4j 数据导入脚本
    └── analyze.cypher               # 核心图算法分析脚本
```

---

## 🚀 快速开始

### 环境要求
- VMware/VirtualBox 虚拟机
- CentOS 7.9+
- Java 11+
- Python 3+

### 运行步骤

```bash
# 1. 启动 Neo4j 服务
systemctl start neo4j

# 2. 生成模拟数据
python3 src/generate_data.py

# 3. 复制数据到 Neo4j import 目录
cp transactions.csv /var/lib/neo4j/import/
chown neo4j:neo4j /var/lib/neo4j/import/transactions.csv

# 4. 导入数据到 Neo4j
cat src/load_data.cypher | cypher-shell -u neo4j -p <your_password>

# 5. 运行分析
cat src/analyze.cypher | cypher-shell -u neo4j -p <your_password>
```

---

## 📊 核心算法

### 1. 洗钱环路检测 (Cycle Detection)
```cypher
MATCH (a:Account)-[:TRANSFER]->(b:Account)-[:TRANSFER]->(c:Account)-[:TRANSFER]->(a:Account)
WHERE a.name <> b.name AND b.name <> c.name AND c.name <> a.name
RETURN a.name, b.name, c.name, '洗钱嫌疑' AS status
```

### 2. 资金枢纽识别 (Degree Centrality)
```cypher
MATCH (u:Account)-[t:TRANSFER]->()
WITH u, count(t) AS outDegree, sum(t.amount) AS outAmount
WHERE outDegree > 5
RETURN u.name, outDegree, outAmount
ORDER BY outAmount DESC
```

### 3. 穿透式可视化查询
```cypher
MATCH path = (a:Account)-[:TRANSFER*1..5]->(b:Account)
WHERE a.name IN ['criminal_master', 'mule_1', 'mule_2', 'mule_3', 'mule_4']
RETURN path LIMIT 200
```

---

## 📈 项目成果

| 指标 | 数值 |
|------|------|
| 交易数据总量 | 10,101 条 |
| 账户节点数 | ~1,000 个 |
| 识别洗钱团伙 | 5 人（criminal_master + 4 mule） |
| 团伙转出总额 | 2,100 万+ |
| 普通用户平均转出 | ~5 万 |
| 风险识别倍数 | 40 倍+ |

---

## 📚 参考文档

- [Neo4j 官方文档](https://neo4j.com/docs/)
- [Cypher 查询语言](https://neo4j.com/docs/cypher-manual/current/)
- [图算法入门](https://neo4j.com/docs/graph-data-science/current/)

---

## 📝 License

本项目仅用于学习用途。

---

## ⚠️ 安全说明

> 本项目所有代码和文档均在本地虚拟机环境中运行，不涉及任何真实用户数据或外网暴露。
> 文档中的 IP 地址和密码已脱敏处理，请根据实际环境替换。
