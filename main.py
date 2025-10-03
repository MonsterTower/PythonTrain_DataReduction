import os
import time
import tracemalloc
import multiprocessing as mp
from compilers_and_parsers import encode_preprocessed, encode_raw

root_dir = "D:/Work/PythonProject/Datas"
processes_count = max(1, mp.cpu_count() - 1)
is_single_process = False
is_data_checker_enable = True
fileMaxCount = 999999

def process_file(path, mode):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    header, dataStart = [], 0
    if lines and lines[0].startswith("#"):
        header.append(lines[0])
        if len(lines) > 1 and lines[1].startswith("#"):
            header.append(lines[1])
            if len(lines) > 2:
                header.append(lines[2]); dataStart = 3
        else:
            if len(lines) > 1:
                header.append(lines[1]); dataStart = 2
    else:
        if lines:
            header.append(lines[0]); dataStart = 1
    new_path = path.replace("Datas", "DatasBins")
    new_path = new_path.replace("txt", "bin")
    os.makedirs(os.path.dirname(new_path), exist_ok=True)
    with open(new_path, "wb") as fout:
        for line in lines[dataStart:]:
            if not line.strip():
                continue
            cols = line.strip().split()
            if len(cols) < 2:
                continue
            try:
                x = float(cols[0])
                y = float(cols[1])
            except:
                continue
            if mode == "preprocessed":
                fout.write(encode_preprocessed(x, y))
            elif mode == "raw":
                fout.write(encode_raw(x, y))
            else:
                raise ValueError(f"Unknown mode: {mode}")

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
                    if fn.endswith(".txt"):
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