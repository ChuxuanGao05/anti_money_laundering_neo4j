// 1. 创建索引
CREATE INDEX FOR (u:Account) ON (u.name);

// 2. 导入数据
LOAD CSV WITH HEADERS FROM 'file:///transactions.csv' AS row
MERGE (sender:Account {name: row.sender})
MERGE (receiver:Account {name: row.receiver})
CREATE (sender)-[t:TRANSFER {
    amount: toFloat(row.amount), 
    label: row.label
}]->(receiver);
