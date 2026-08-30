// 1. 环路检测 (洗钱团伙)
MATCH (a:Account)-[:TRANSFER]->(b:Account)-[:TRANSFER]->(c:Account)-[:TRANSFER]->(a:Account)
WHERE a.name <> b.name AND b.name <> c.name AND c.name <> a.name
RETURN a.name, b.name, c.name, '洗钱嫌疑' AS status
LIMIT 20;

// 2. 资金枢纽识别 (度中心性)
MATCH (u:Account)-[t:TRANSFER]->()
WITH u, count(t) AS outDegree, sum(t.amount) AS outAmount
WHERE outDegree > 5
RETURN u.name, outDegree, outAmount
ORDER BY outAmount DESC
LIMIT 10;

// 3. 可视化查询
MATCH path = (a:Account)-[:TRANSFER*1..5]->(b:Account)
WHERE a.name IN ['criminal_master', 'mule_1', 'mule_2', 'mule_3', 'mule_4']
RETURN path LIMIT 200;
