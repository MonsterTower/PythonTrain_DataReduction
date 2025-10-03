import os
import time
import multiprocessing as mp
'''
文件数据上下限统计器
独立的一个脚本，拿FilesOperator修改过来的。
'''
# 根目录,这个目录下放着的是DRIAMS打头的文件夹
rootDir = "D:/Work/PythonProject/Datas"
isDataCheckerEnable = True

global_x_min= float('inf')
global_x_max =float('-inf')
global_y_min=float('inf')
global_y_max =float('-inf')
count = 0

def ProcessFile(path, mode):
    global global_x_min, global_x_max, global_y_min, global_y_max, count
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
        if lines: header.append(lines[0]); dataStart = 1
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
def CollectFiles():
    tasks = []
    global count
    for dname in os.listdir(rootDir):
        dpath = os.path.join(rootDir, dname)
        if not os.path.isdir(dpath) or not dname.upper().startswith("DRIAMS"):
            continue
        for mode, sub in [#("preprocessed", "preprocessed"),
                          ("raw", "raw")
                          ]:
            subdir = os.path.join(dpath, sub)
            for dp, _, files in os.walk(subdir):
                for fn in files:
                    if fn.endswith(".txt"):
                        count+=1
                        tasks.append((os.path.join(dp, fn), mode))
    return tasks
if __name__ == "__main__":
    if(isDataCheckerEnable):
        start_time = time.time()
        tracemalloc.start()
    files = CollectFiles()
    for path, mode in files:
        ProcessFile(path, mode)
    if(isDataCheckerEnable):
        end_time = time.time()
        print(f"程序运行耗时: {(end_time - start_time):.4f} 秒")
    print(f"第一列范围: {global_x_min},{global_x_max}")
    print(f"第二列范围: {global_y_min},{global_y_max}")
    print(f"文件总数: {count}")