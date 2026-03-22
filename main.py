# main.py
import time
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from db_utils import create_table_if_not_exists, save_json_data, load_latest_data
from agents import generate_intros, extract_and_validate_intro, is_valid_info

def run_pipeline():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    raw_table = f"{timestamp}_raw"
    struct_table = f"{timestamp}_struct"
    
    print(f"\n[{datetime.now()}] 开始执行 LangChain Pipeline")

    # === Step 1: 生成原始数据 ===
    print("→ Agent 1: 生成自我介绍...")
    intros = generate_intros(5)  # 先用5条测试
    create_table_if_not_exists(raw_table)
    save_json_data(raw_table, intros)
    print(f"  保存 {len(intros)} 条到 {raw_table}")

    # === Step 2: 提取结构化数据 ===
    print("→ Agent 2: 提取结构化信息...")
    structured = []
    for intro in intros:
        info = extract_and_validate_intro(intro)
        structured.append(info)
    
    create_table_if_not_exists(struct_table)
    save_json_data(struct_table, structured)
    print(f"  保存到 {struct_table}")

    # === Step 3: 校验 & 修正 ===
    valid_count = sum(1 for info in structured if is_valid_info(info))
    print(f"→ Agent 3: 校验完成 ({valid_count}/{len(structured)} 有效)")

    if valid_count < len(structured):
        print("  → 修正无效数据...")
        corrected = []
        for i, intro in enumerate(intros):
            if not is_valid_info(structured[i]):
                new_info = extract_and_validate_intro(intro)
                corrected.append(new_info)
            else:
                corrected.append(structured[i])
        
        fixed_table = f"{timestamp}_fixed"
        create_table_if_not_exists(fixed_table)
        save_json_data(fixed_table, corrected)
        print(f"  修正数据保存到 {fixed_table}")

    print("✅ LangChain Pipeline 完成!\n")

# if __name__ == "__main__":
#     run_pipeline()  # 立即运行一次
#     while(1):
#         # 每30分钟运行一次
#         scheduler = BlockingScheduler()
#         scheduler.add_job(run_pipeline, 'interval', minutes=7)
        
#         try:
#             scheduler.start()
#             print("⏰ LangChain 调度器启动 (每7分钟)")
#             run_pipeline()
#         except KeyboardInterrupt:
#             print("\n程序终止")

if __name__ == "__main__":
    scheduler = BlockingScheduler()
    scheduler.add_job(run_pipeline, 'interval', minutes=7)
    print("⏰ 调度器启动（首次运行将在7分钟后）...")
    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("终止")