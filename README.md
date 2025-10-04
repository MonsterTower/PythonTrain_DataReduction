# 源代码[MonsterTower/PythonTrain_DataReduction · GitHub](https://github.com/MonsterTower/PythonTrain_DataReduction)

# 作业要求

数据资源文件：[https://datadryad.org/stash/dataset/doi:10.5061/dryad.bzkh1899q]()

- [DRIAMS_B.tar.gz](https://datadryad.org/stash/downloads/file_stream/1144870 "DRIAMS_B.tar.gz")3.69 GB

有30万个质谱数据文件，每个质谱数据文件至少有20000个以上的{质量-强度}数据对，占用磁盘空间几百GB。若每一个数据对节省1个字节，就可以节省5.5GB的磁盘空间。文件尺寸减小也节省了数据处理时文件存取的时间。如何在保持数据精度的情况下，重写这些数据文件，以达到节省磁盘空间占用，是一个挑战。

要求：

1、第一列质量数据至少保留百分之一的精度。

2、第二列强度数据至少保留万分之一的精度。

3、为节省空间，去掉每个数据文件头部的注释行，文件名保持不变。

4、每个文件的存储格式可以是文本，也可以是二进制。

5、不使用压缩技术。

6、只处理raw和preprocessed目录，无须处理binned_6000目录。

7、把文件重写到另外的目录，不覆盖原文件，以便多次调试、比较。

提交作业时请报告DRIAMS_B的preprocessed和raw两目录处理前后的存储空间大小的对比数据，并简要说明减少文件大小的处理原理。

（DRIAMS_B的preprocessed和raw两个目录12832个文件处理前后的存储空间大小为：7,772,813,285字节，7.23GB）

# 分析

在preprocessed与raw中找出一对Hash值相等的文件，对比行数。发现前者的行数基本均小于后者。

不难发现在数据从raw处理成preprocessed其实是丢了几个数据的。所以一开始的“逆向得出原数据的处理算法，然后完全摒弃掉preprocessed数据”的想法应该是不太行得通了。

所以就忽略二者的关联，分别处理。

首先看到raw数据，里面任取一行

```
2000.39786581554 0.000118745851404571 \n
```

txt文本储存，UTF-8无BOM，纯ASCII字符，所以每一行的占用是16+1+20+1+1（算进空格、小数点和换行符）共计39字符，也就是占用39个字节

（如果是\r\n换行的话，那就多一个字节，共计40个字节）

题目已经提到删除头部注释行，所以这部分就不考虑了。

我们要做的，就是把<u>每个数据对</u>在精度范围内尽可能的减少空间占用量。

但在进行数据精简之前，我必须先找出这些数据的值的范围

原本以为通过对作业1的操作函数进行修改，应该很容易可以实现一个统计脚本，注意不要启用多进程，多进程不适合数据汇总，要进程间通信。

用单进程随便跑一跑：

对preprocessed文件来说：

```
程序运行耗时: 467.7440 秒
第一列范围: 2000.00019273258,19999.9977740977
第二列范围: 0.0,0.0133375095364858
文件总数: 6416
```

对raw文件来说：

```
程序运行耗时: 538.6513 秒
第一列范围: 1952.89960119788,20273.9642971882
第二列范围: 0.0,1073741864.0
文件总数: 6416
```

对于raw文件来说，他的第二列是整数。而preprocessed是一个极小的小数。

我们把它拆成两种情况来解析，可以最大程度的节省占用

# 思路

#### 1. 仍然使用文本储存

对第一列的精度要求是百分之一，对第二列的精度要求是万分之一。

保险起见问了一手老师，这个要求的意思是有效位数可以分别保留至 十进制下的百分之一位 和 万分之一位。

我们取出上述分析结果中，占用位数最多的情况：

```
preprocessed
19999.9977740977 0.0133375095364858 \n
raw
20273.9642971882 1073741864 \n
```

由于两种数据的第二列存在明显差异，我们对preprocessed的第二列作“取百分位至万分位”，对raw作“取整数”。

```
preprocessed
19999.99 0.0133 \n
raw
20273.96 1073741864 \n
```

固定位数后，连空格和换行这种拿来分隔的符号，以及小数点，都可以去掉了：

```
preprocessed
1999999133
raw
20273961073741864
```

到这里，已经把39个字节节省到了preprocessed下的10字节和raw下的17字节。

解析的时候，取前7位，x0.01作为第一列数据

然后其余部分，preprocessed模式下x0.0001作为第二列数据，raw模式下不变作为第二列数据。

#### 2.二进制储存

使用文本储存无疑是十分低效的。我们考虑将其转为二进制储存。

先拿float，也就是64位浮点数尝试。在控制台里面尝试一下：

```
>>> a = (float)(2000.39786581554)
>>> a
2000.39786581554
>>> b = (float)(0.000118745851404571)
>>> b
0.000118745851404571
```

我猜测原来的数据就是使用float64进行计算和储存的。这里似乎完全不会丢精度...

保险起见，引入decimal库来测算精度。

```
from decimal import Decimal, getcontext  
getcontext().prec = 50  # 十进制 50 位  
num_str = "0.000118745851404571"  
f64 = float(num_str)  
dec = Decimal(num_str)  
error = abs(dec - Decimal(f64))  
print("原始数字:", num_str)  
print("float64 表示:", f64)  
print("Decimal 表示:", dec)  
print("误差:", error)
---
原始数字: 0.000118745851404571
float64 表示: 0.000118745851404571
Decimal 表示: 0.000118745851404571
误差: 6.498973873011237856189836747944355010986328125E-21
```

作业要求内，对第一列的精度要求是百分之一，对第二列的精度要求是万分之一，毫无疑问是够用的。

一个float是8个字节，两个值也就是16字节。字节对齐之后可以省去分隔符，小数点也会被包含进IEEE标准本身中，也可以省去。

也就是说，在完全不丢失精度的前提下，float64至少可以把39个字节节省到16字节。

当然，对于raw的第二列来说，他是整数且最大值是1073741864，没有超过2147483647，所以也可以通过int32来储存即可。此时就可以节省到12字节

相应的，float32进行测试：

```
原始数字: 0.000118745851404571
float32 表示: 0.000118745855
Decimal 表示: 0.000118745851404571
误差: 3.301932450870513916015625E-12
---
原始数字: 19999.9977740977
float32 表示: 19999.998
Decimal 表示: 19999.9977740977
误差: 0.0002727773
```

也是够用的呀！

那么此时，已经把39个字节节省到8字节了。

#### 3.最终方案

如果我们把思路1和思路2结合起来，会发生什么？

别忘了，思路1的结果是把所有数据对整合成一个10或17位的十进制整数。这可是整数啊！拿字符串储存整数，难道不是一件极度奢侈的事情嘛？上二进制！

要储存10或17位的十进制整数，使用int32是不够的，它的范围是-2147483648~2147483647。就算用unsigned int，也只能翻倍。充其量就是10位十进制数。但我们都走到这里了，完全可以自己写解析器的。

下面我们分析一下10位和17位整数分别占用多大空间：

log2​(9,999,999,999)≈33.2 bits，向上取整到5字节

log2​(99,999,999,999,999,999)≈56.5 bits，向上取整到8字节

不难发现二者都是刚好超过4字节和7字节的。所以我们不妨进一步分析

10位的那个情况，最大值只有2027396999(第一列最大值20273.96 第二列取999)，log2(2027396999)≈30.9bits，4字节。

17位的那个情况，最大值是20273969999999999(第一列最大值20273.96 第二列取9999999999)，log2(20273969999999999)≈54.2，7字节

那么此时，已经把39个字节节省到4 or 7字节了。

| 实现方法          | preprocessed占用 | raw占用 | 是否有损 | 总占用比例  |
| ------------- | -------------- | ----- | ---- | ------ |
| 原数据           | 39字节           | 39字节  | 无损   | 100%   |
| 纯文本切断         | 10字节           | 17字节  | 有损   | 34.62% |
| float64+int32 | 16字节           | 12字节  | 无损   | 48.72% |
| float32+int32 | 8字节            | 8字节   | 有损   | 20.51% |
| 切断+二进制        | 4字节            | 7字节   | 有损   | 14.10% |

# 实现

#### 1.编码器与解码器

先不急着对文件直接批量编辑，而是先写一个小脚本能够实现这一点。

```
def encode_preprocessed(mass, intensity):
    mass_i = int(round(mass * 100))
    intensity_i = int(round(intensity * 10000))
    packed = mass_i * 1000 + intensity_i
    byte_len = (packed.bit_length() + 7) // 8
    return packed.to_bytes(byte_len, "big")

def decode_preprocessed(data: bytes):
    packed = int.from_bytes(data, "big")
    mass_i, intensity_i = divmod(packed, 1000)
    return mass_i / 100.0, intensity_i / 10000.0

def encode_raw(mass, intensity):
    mass_i = int(round(mass * 100))
    intensity_i = int(intensity)
    packed = mass_i * (10**10) + intensity_i
    byte_len = (packed.bit_length() + 7) // 8
    return packed.to_bytes(byte_len, "big")

def decode_raw(data: bytes):
    packed = int.from_bytes(data, "big")
    mass_i, intensity_i = divmod(packed, 10**10)
    return mass_i / 100.0, intensity_i

if __name__ == "__main__":
    preprocessed_data = (19999.5477740977, 0.0133375095364858)
    b_pre = encode_preprocessed(preprocessed_data[0],preprocessed_data[1])
    print("preprocessed 原数据：", preprocessed_data)
    print("preprocessed 存储 (bytes):", b_pre.hex())
    print("preprocessed 还原:", decode_preprocessed(b_pre))
    raw_data = (20273.9642971882, 1073741864)
    b_raw = encode_raw(raw_data[0], raw_data[1])
    print("raw 原数据：", raw_data)
    print("raw 存储 (bytes):", b_raw.hex())
    print("raw 还原:", decode_raw(b_raw))

---
preprocessed 原数据： (19999.5477740977, 0.0133375095364858)
preprocessed 存储 (bytes): 7734e4bd
preprocessed 还原: (19999.55, 0.0133)
raw 原数据： (20273.9642971882, 1073741864)
raw 存储 (bytes): 48070f67fd9028
raw 还原: (20273.96, 1073741864)
```

已经可以完美实现要求了。

#### 2.批量修改

直接使用FileOpreator的逻辑去改就好了。

把脚本分成两种，编码器和解析器。

编码器里面，读取Datas里的东西，去头，然后转码成二进制，保存进DatasBins的同路径同名文件，修改后缀为.bin

```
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
```

解析器里面，读取DatasBins里的东西，按规则分长度读取字节数，转成文本形式，保存进DatasResults的同路径同名文件，修改后缀为.txt

```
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
```

先跑了五十个preproces文件，我就取第一个文件的前三行：

```
原数据
2000.39786581554 0.000118745851404571
2000.81752077507 9.51077985483018e-05
2001.23721977813 7.35753017161297e-05
BIN
0B EC 5E 41 
0B ED 02 51 
0B ED A6 61
解析后
2000.4 0.0001
2000.82 0.0001
2001.24 0.0001
```

符合要求。

再跑五十个raw文件，也是取第一个文件的前三行

```
原数据
1962.39362406668 17902
1962.80927122162 17898
1963.22496241678 17548
BIN
06 F8 C8 86 DC A1 EE
06 F9 2A 50 D0 09 EA
06 F9 89 C6 B7 8C 8C
解析后
1962.39 17902
1962.81 17898
1963.22 17548
```

完美，下班！

最后取消文件个数限制，让他去跑看看能到什么程度。

```
[Top 10 内存使用]
<frozen ntpath>:137: size=1648 KiB, count=12832, average=132 B
D:\Work\PythonProject\DataReduction\main.py:64: size=805 KiB, count=12803, average=64 B
<frozen importlib._bootstrap_external>:780: size=498 KiB, count=5005, average=102 B
<frozen importlib._bootstrap>:488: size=45.3 KiB, count=345, average=134 B
C:\Users\MonsterTower\AppData\Local\Programs\Python\Python313\Lib\locale.py:864: size=12.8 KiB, count=2, average=6528 B
C:\Users\MonsterTower\AppData\Local\Programs\Python\Python313\Lib\multiprocessing\pool.py:181: size=10.2 KiB, count=62, average=169 B
C:\Users\MonsterTower\AppData\Local\Programs\Python\Python313\Lib\locale.py:1469: size=9304 B, count=2, average=4652 B
C:\Users\MonsterTower\AppData\Local\Programs\Python\Python313\Lib\multiprocessing\popen_spawn_win32.py:76: size=8546 B, count=195, average=44 B
C:\Users\MonsterTower\AppData\Local\Programs\Python\Python313\Lib\multiprocessing\popen_spawn_win32.py:90: size=6264 B, count=31, average=202 B
C:\Users\MonsterTower\AppData\Local\Programs\Python\Python313\Lib\multiprocessing\context.py:337: size=6208 B, count=31, average=200 B
程序运行耗时: 31.9707 秒
```

处理结果：

7.23 GB (7,772,813,285 字节)

到

1.36 GB (1,465,527,013 字节)

体积为原来的18.85%
