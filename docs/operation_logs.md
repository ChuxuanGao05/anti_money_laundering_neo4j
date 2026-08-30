# 虚拟机操作日志

本文档记录了项目搭建过程中的关键操作和输出结果。

---

## 2026-08-30 操作记录

### 1. 系统信息确认
```bash
[root@node11 ~]# cat /etc/redhat-release
CentOS Linux release 7.9.2009 (Core)

[root@node11 ~]# uname -r
3.10.0-1160.71.1.el7.x86_64

[root@node11 ~]# ip addr
2: ens33: <BROADCAST,MULTICAST,UP,LOWER_UP>
    inet 192.168.x.x/24 brd 192.168.x.255 scope global noprefixroute dynamic ens33
```

### 2. YUM 源更换
```bash
[root@node11 ~]# curl -o /etc/yum.repos.d/CentOS-Base.repo https://mirrors.aliyun.com/repo/Centos-7.repo
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100  2523  100  2523    0     0   3897      0 --:--:-- --:--:-- --:--:--  3899

[root@node11 ~]# yum clean all && yum makecache
Loaded plugins: fastestmirror
Cleaning repos: base extras updates
...
Metadata Cache Created
```

### 3. Java 版本切换
```bash
[root@node11 ~]# alternatives --config java

There are 3 programs which provide 'java'.

  Selection    Command
-----------------------------------------------
*+ 1           java-1.8.0-openjdk.x86_64
   2           java-1.7.0-openjdk.x86_64
   3           java-11-openjdk.x86_64

Enter to keep the current selection[+], or type selection number: 3

[root@node11 ~]# java -version
openjdk version "11.0.23" 2024-04-16 LTS
OpenJDK Runtime Environment (Red_Hat-11.0.23.0.9-2.el7_9) (build 11.0.23+9-LTS)
OpenJDK 64-Bit Server VM (Red_Hat-11.0.23.0.9-2.el7_9) (build 11.0.23+9-LTS, mixed mode, sharing)
```

### 4. Neo4j 安装与配置
```bash
[root@node11 ~]# yum install -y neo4j
Loaded plugins: fastestmirror
...
Installed:
  neo4j.noarch 0:4.4.12-1

Complete!

[root@node11 ~]# sed -i 's/#dbms.default_listen_address=0.0.0.0/dbms.default_listen_address=0.0.0.0/' /etc/neo4j/neo4j.conf

[root@node11 ~]# grep "default_listen_address" /etc/neo4j/neo4j.conf
dbms.default_listen_address=0.0.0.0

[root@node11 ~]# firewall-cmd --zone=public --add-port=7474/tcp --permanent
success
[root@node11 ~]# firewall-cmd --zone=public --add-port=7687/tcp --permanent
success
[root@node11 ~]# firewall-cmd --reload
success

[root@node11 ~]# systemctl start neo4j
[root@node11 ~]# systemctl status neo4j
● neo4j.service - Neo4j Graph Database
   Active: active (running) since Sun 2026-08-30 22:53:06 CST; 61ms ago
```

### 5. 访问验证
- **Web 界面**: http://192.168.x.x:7474 (替换为你的虚拟机 IP)
- **默认账号**: neo4j / neo4j（首次登录需修改密码）

### 6. 数据生成
```bash
[root@node11 ~]# python3 generate_data.py
开始生成数据到 transactions.csv...
数据生成完毕！

[root@node11 ~]# wc -l transactions.csv
10101 transactions.csv
```

### 7. 数据导入
```bash
[root@node11 ~]# cp transactions.csv /var/lib/neo4j/import/
[root@node11 ~]# chown neo4j:neo4j /var/lib/neo4j/import/transactions.csv

[root@node11 ~]# cat /var/lib/neo4j/import/load_data.cypher | cypher-shell -u neo4j -p <your_password>
# (无输出 = 成功)
```

### 8. 图算法分析结果
```bash
# 环路检测
[root@node11 ~]# echo "MATCH (a:Account)-[:TRANSFER]->(b:Account)-[:TRANSFER]->(c:Account)-[:TRANSFER]->(a:Account) WHERE a.name <> b.name AND b.name <> c.name AND c.name <> a.name RETURN a.name, b.name, c.name, '洗钱嫌疑' AS status LIMIT 20;" | cypher-shell -u neo4j -p <your_password>

a.name, b.name, c.name, status
"user_710", "user_98", "user_128", "洗钱嫌疑"
"user_196", "user_492", "user_128", "洗钱嫌疑"
"user_809", "user_610", "user_738", "洗钱嫌疑"
...

# 资金枢纽识别
[root@node11 ~]# echo "MATCH (u:Account)-[t:TRANSFER]->() WITH u, count(t) AS outDegree, sum(t.amount) AS outAmount WHERE outDegree > 5 RETURN u.name, outDegree, outAmount ORDER BY outAmount DESC LIMIT 10;" | cypher-shell -u neo4j -p <your_password>

u.name, outDegree, outAmount
"mule_4", 60, 4556170.0
"mule_3", 59, 4354075.0
"mule_2", 59, 4325021.0
"mule_1", 53, 3957018.0
"criminal_master", 53, 3919406.0
"user_680", 18, 56093.18
...
```

---

## 关键问题解决记录

### 问题 1: Neo4j 启动失败
**报错信息**:
```
Unsupported Java 1.8.0_412 detected. Please use Oracle(R) Java(TM) 11
```

**解决方案**:
```bash
yum install -y java-11-openjdk java-11-openjdk-devel
alternatives --config java  # 选择 3 (Java 11)
systemctl restart neo4j
```

### 问题 2: Neo4j 无法远程访问
**原因**: 默认监听地址为 `127.0.0.1`

**解决方案**:
```bash
sed -i 's/#dbms.default_listen_address=0.0.0.0/dbms.default_listen_address=0.0.0.0/' /etc/neo4j/neo4j.conf
systemctl restart neo4j
```

### 问题 3: CSV 导入时间格式报错
**报错信息**:
```
Text cannot be parsed to a DateTime
"2023-08-07 10:00:01"
```

**解决方案**:
在 Cypher 脚本中去掉 timestamp 字段（或使用 `replace` 函数转换格式）。

---

## 项目成果总结

| 指标 | 数值 |
|------|------|
| 交易数据总量 | 10,101 条 |
| 账户节点数 | ~1,000 个 |
| 转账关系数 | ~10,000 条 |
| 识别洗钱团伙 | 5 人（criminal_master + 4 mule） |
| 团伙转出总额 | 2,100 万+ |
| 普通用户平均转出 | ~5 万 |
| 风险识别倍数 | 40 倍+ |

---

## 安全说明

> 本文档中的 IP 地址已脱敏处理（替换为 `192.168.x.x`），实际部署时请替换为你的真实内网 IP。
> 
> 本项目仅在本地虚拟机环境中运行，不涉及外网暴露。
