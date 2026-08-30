import csv
import random
from datetime import datetime, timedelta

# 配置
NORMAL_COUNT = 10000  # 正常交易数
LAUNDERING_COUNT = 100 # 洗钱交易数
FILENAME = 'transactions.csv'

def random_time():
    start = datetime(2023, 1, 1)
    dt = start + timedelta(seconds=random.randint(0, 365*24*3600))
    return dt.strftime('%Y-%m-%dT%H:%M:%S')

print(f"开始生成数据到 {FILENAME}...")

with open(FILENAME, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['transaction_id', 'sender', 'receiver', 'amount', 'timestamp', 'label'])

    # 1. 生成正常交易
    for i in range(NORMAL_COUNT):
        sender = f"user_{random.randint(1, 1000)}"
        receiver = f"user_{random.randint(1, 1000)}"
        while sender == receiver: # 避免自环
            receiver = f"user_{random.randint(1, 1000)}"
        amount = round(random.uniform(10, 5000), 2)
        writer.writerow([i, sender, receiver, amount, random_time(), 'normal'])

    # 2. 生成洗钱团伙交易 (环形: A -> B -> C -> D -> A)
    base_id = NORMAL_COUNT
    # 创建一个团伙
    gang_users = ['criminal_master', 'mule_1', 'mule_2', 'mule_3', 'mule_4']
    
    for i in range(LAUNDERING_COUNT):
        # 随机选择团伙中的一个环路
        start_idx = random.randint(0, len(gang_users)-1)
        # 构建 2-4 人长度的环
        path_len = random.randint(2, 4)
        
        for j in range(path_len):
            u1 = gang_users[(start_idx + j) % len(gang_users)]
            u2 = gang_users[(start_idx + j + 1) % len(gang_users)]
            
            # 快进快出，金额较大，带有特定数字(如整千)
            amount = round(random.uniform(50000, 100000), 0) 
            # 时间间隔非常短 (几分钟内)
            timestamp = datetime(2023, 6, 1, 12, 0, 0) + timedelta(minutes=random.randint(0, 5))
            
            writer.writerow([base_id, u1, u2, amount, timestamp.strftime('%Y-%m-%dT%H:%M:%S'), 'suspicious'])
            base_id += 1

print("数据生成完毕！")
