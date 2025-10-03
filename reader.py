import os
import time
import tracemalloc
import multiprocessing as mp
from compilers_and_parsers import decode_preprocessed, decode_raw

root_dir = "D:/Work/PythonProject/DatasBins"
processes_count = max(1, mp.cpu_count() - 1)
is_single_process = False
is_data_checker_enable = True
fileMaxCount = 50

def process_file(path, mode):
    with open(path, "rb") as f:
        data = f.read()
    if mode == "preprocessed":
        chunk_size = 4
        decode_fn = decode_preprocessed
    elif mode == "raw":
        chunk_size = 7
        decode_fn = decode_raw
    else:
        raise ValueError(f"Unknown mode: {mode}")
    lines = []
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i + chunk_size]
        if len(chunk) != chunk_size:
            # 遇到不完整块直接跳过
            continue
        x, y = decode_fn(chunk)
        lines.append(f"{x} {y}\n")
    new_path = path.replace("DatasBins", "DatasResults")
    new_path = new_path.replace(".bin", ".txt")
    os.makedirs(os.path.dirname(new_path), exist_ok=True)
    with open(new_path, "w", encoding="utf-8") as fout:
        fout.writelines(lines)

def collect_files():
    tasks = []
    count=0
    for dname in os.listdir(root_dir):
        dpath = os.path.join(root_dir, dname)
        if not os.path.isdir(dpath) or not dname.upper().startswith("DRIAMS"):
            continue
        for mode, sub in [("preprocessed", "preprocessed"),
                          ("raw", "raw")]:
            subdir = os.path.join(dpath, sub)
            for dp, _, files in os.walk(subdir):
                for fn in files:
                    if fn.endswith(".bin"):
                        tasks.append((os.path.join(dp, fn), mode))
                        count +=1
                        if count > fileMaxCount:
                            return tasks
    return tasks

if __name__ == "__main__":
    if(is_data_checker_enable):
        start_time = time.time()
        tracemalloc.start()
    files = collect_files()
    if (is_single_process):
        for path, mode in files:
            process_file(path, mode)
    else:
        #否则调用进程池来并发，避免1核有难31核围观
        with mp.Pool(processes_count) as pool:
            pool.starmap(process_file, files)

    if(is_data_checker_enable):
        end_time = time.time()
        snapshot = tracemalloc.take_snapshot()
        top_stats = snapshot.statistics('lineno')
        print("[Top 10 内存使用]")
        for stat in top_stats[:10]:
            print(stat)
        print(f"程序运行耗时: {(end_time - start_time):.4f} 秒")