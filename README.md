# Acme 档案中心 · 新手路径穿越题

零依赖、跨平台（Windows / Linux / macOS 都能直接跑），启动即用。

## 跑起来

```bash
python app.py                 # http://127.0.0.1:5000
python app.py 9000            # 换端口
```

或者：

```bash
docker compose up -d
```

## 文件说明

| 文件 | 用途 |
| --- | --- |
| `app.py` | 题目本体，启动时自动在 `instance/` 下生成档案、运维配置和 flag 文件 |
| `challenge.md` | 题面 + 三层提示（可直接给选手） |
| `solve.py` | 参考解法，五步打到底 |
| `WP.md` | 完整 writeup，含修复建议 |
| `Dockerfile` / `docker-compose.yml` | 容器化部署 |

## 预期攻击链

```
/download?file=....//app.py                 # 单次 replace 绕过，读到服务端源码
   -> 源码里 FLAG_FILE = "data/flag_9f8a3c1d.txt"
/download?file=data/flag_9f8a3c1d.txt       # 读 flag
```

## 换题 / 调难度

- 换 flag：改 `app.py` 里的 `FLAG` 常量，重启自动重建
- 换 flag 文件名：改 `FLAG_FILE`
- 加难度：
  - 过滤改成 `while "../" in p: p = p.replace("../","")`（双写失效，得换 URL 编码或 `....\/` 思路）
  - 或过滤 `..`、`%2e`、`/` 之后要求用 `data/` 相对路径 + 其他入口
- 降难度：把 404 页面里「清洗后：」那行删掉，选手要自己推测过滤规则

## 自测

```bash
python solve.py
# [5] 直接读它 -> flag{tr4v3rs4l_b34ts_n41v3_r3pl4c3}
```

## 本地测试

启动/停止/自检与选手视角的逐步清单见 [TESTING.md](TESTING.md)。当前实例：http://127.0.0.1:5000 （局域网 http://192.168.80.221:5000 ）。

