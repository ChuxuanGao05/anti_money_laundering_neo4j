# CentOS 7 虚拟机环境搭建指南

本文档详细记录了在 CentOS 7 虚拟机上搭建大数据项目环境的全过程。

---

## 一、虚拟机基础配置

### 1.1 系统信息
- **操作系统**: CentOS Linux 7 (Core)
- **内核版本**: 3.10.0-1160.71.1.el7.x86_64
- **主机名**: node11
- **IP 地址**: 192.168.x.x (内网地址，已脱敏)

### 1.2 网络配置（静态 IP）
```bash
# 编辑网络配置文件
vi /etc/sysconfig/network-scripts/ifcfg-ens33

# 关键配置项
BOOTPROTO=static
ONBOOT=yes
IPADDR=192.168.x.x    # 替换为你的内网 IP
NETMASK=255.255.255.0
GATEWAY=192.168.x.2   # 替换为你的网关
DNS1=8.8.8.8
DNS2=114.114.114.114

# 重启网络服务
systemctl restart network
```

### 1.3 YUM 源优化
由于 CentOS 7 官方源已停止维护，更换为阿里云镜像源：
```bash
# 备份原有源
mkdir -p /etc/yum.repos.d/backup
mv /etc/yum.repos.d/CentOS-*.repo /etc/yum.repos.d/backup/

# 下载阿里云源
curl -o /etc/yum.repos.d/CentOS-Base.repo https://mirrors.aliyun.com/repo/Centos-7.repo

# 清除缓存并重建
yum clean all
yum makecache
```

---

## 二、Java 环境配置

### 2.1 安装 JDK 11
```bash
yum install -y java-11-openjdk java-11-openjdk-devel
```

### 2.2 切换 Java 版本
```bash
# 查看已安装的 Java 版本
alternatives --config java
# 选择 java-11-openjdk

# 配置环境变量
echo 'export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-11.0.23.0.9-2.el7_9.x86_64' > /etc/profile.d/java11.sh
echo 'export PATH=$JAVA_HOME/bin:$PATH' >> /etc/profile.d/java11.sh
source /etc/profile.d/java11.sh

# 验证
java -version
# 输出: openjdk version "11.0.23" 2024-04-16 LTS
```

---

## 三、Neo4j 图数据库部署

### 3.1 安装 Neo4j
```bash
# 添加 Neo4j YUM 源
cat <<EOF > /etc/yum.repos.d/neo4j.repo
[neo4j]
name=Neo4j RPM Repository
baseurl=https://yum.neo4j.com/stable
enabled=1
gpgcheck=1
gpgkey=https://debian.neo4j.com/neotechnology.gpg.key
EOF

# 安装 Neo4j
yum install -y neo4j
```

### 3.2 配置远程访问
```bash
# 修改监听地址为 0.0.0.0（允许远程连接）
sed -i 's/#dbms.default_listen_address=0.0.0.0/dbms.default_listen_address=0.0.0.0/' /etc/neo4j/neo4j.conf
```

### 3.3 配置防火墙
```bash
# 开放 Neo4j 端口
firewall-cmd --zone=public --add-port=7474/tcp --permanent  # Web 界面
firewall-cmd --zone=public --add-port=7687/tcp --permanent  # Bolt 协议
firewall-cmd --reload
```

### 3.4 启动服务
```bash
systemctl start neo4j
systemctl enable neo4j
systemctl status neo4j
# 输出: Active: active (running)
```

### 3.5 访问验证
- **Web 界面**: http://192.168.x.x:7474 (替换为你的虚拟机 IP)
- **默认账号**: neo4j / neo4j（首次登录需修改密码）

---

## 四、Python 环境配置

### 4.1 安装 Python 3
```bash
yum install -y python3 python3-pip
```

### 4.2 验证安装
```bash
python3 --version
pip3 --version
```

---

## 五、大数据项目实战：反洗钱风控系统

### 5.1 数据生成
```bash
python3 generate_data.py
# 输出: 数据生成完毕！
```

### 5.2 数据导入 Neo4j
```bash
# 复制数据到 import 目录
cp transactions.csv /var/lib/neo4j/import/
chown neo4j:neo4j /var/lib/neo4j/import/transactions.csv

# 执行导入
cat /var/lib/neo4j/import/load_data.cypher | cypher-shell -u neo4j -p <your_password>
```

### 5.3 图算法分析
```bash
# 环路检测（洗钱团伙）
echo "MATCH (a:Account)-[:TRANSFER]->(b:Account)-[:TRANSFER]->(c:Account)-[:TRANSFER]->(a:Account) WHERE a.name <> b.name AND b.name <> c.name AND c.name <> a.name RETURN a.name, b.name, c.name, '洗钱嫌疑' AS status LIMIT 20;" | cypher-shell -u neo4j -p <your_password>

# 资金枢纽识别
echo "MATCH (u:Account)-[t:TRANSFER]->() WITH u, count(t) AS outDegree, sum(t.amount) AS outAmount WHERE outDegree > 5 RETURN u.name, outDegree, outAmount ORDER BY outAmount DESC LIMIT 10;" | cypher-shell -u neo4j -p <your_password>
```

### 5.4 分析结果
- **洗钱团伙**: criminal_master, mule_1, mule_2, mule_3, mule_4
- **可疑账户转出总额**: 400万+（远超普通用户的 5万）

---

## 六、故障排查记录

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| Neo4j 无法启动 | Java 8 不兼容 | 升级到 Java 11 |
| Neo4j 无法远程访问 | 监听地址为 127.0.0.1 | 修改为 0.0.0.0 |
| 防火墙拦截端口 | 未开放 7474/7687 | firewall-cmd 添加端口 |
| CSV 导入报错 | 时间格式不兼容 | 去掉 timestamp 字段 |

---

## 七、大数据技术栈总结

| 组件 | 版本 | 用途 |
|------|------|------|
| CentOS | 7.9 | 服务器操作系统 |
| Java | OpenJDK 11 | Neo4j 运行环境 |
| Neo4j | 4.x Community | 图数据库 |
| Python | 3.x | 数据生成与处理 |
| Cypher | - | 图查询语言 |
