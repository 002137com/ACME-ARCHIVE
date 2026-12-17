# Acme 档案中心

> 难度：新手（★☆☆，需要两步）
> 知识点：任意文件读取 · `str_replace` 单次过滤绕过 · 源码审计
> flag 格式：`flag{...}`

## 背景

Acme 集团把内部合同档案搬到了这个下载站。运维图省事，下载接口直接用
`os.path.join(ROOT, file)` 拼路径，只在前面对 `../` 做了一次 `replace` 删除。
档案站里还留着后端源码、运维配置和一个只有运维知道文件名的 flag 文件。

你的任务：把 flag 读出来。

## 环境

```bash
python app.py            # 需要 Python 3.8+，无第三方依赖
# 打开 http://127.0.0.1:5000
```

或者 `docker compose up -d`（映射 5000）。

## 入口

- 首页列出三个公开档案，链接形如 `/download?file=public/readme.txt`
- `robots.txt` 里写了 `Disallow: /data`
- 首页源码里有两句开发者的注释

## 提示（先自己想，卡住再看，一层一层来）

<details><summary>提示一：注入点在哪</summary>

下载接口的 `file` 参数会直接拼进服务端路径。试试 `?file=../app.py`，
看 404 页面里「清洗后」那一行变成了什么——你会发现 `../` 被删掉了。
</details>

<details><summary>提示二：为什么删一次不等删干净</summary>

过滤是「先删除、再拼接」，而且只删一轮。那么能不能构造一段字符，删掉一轮 `../` 之后，
残留的部分**又变成** `../`？想想 `....//` 里 `../` 出现在第几个字符。
</details>

<details><summary>提示三：flag 文件名怎么来</summary>

flag 文件名是随机的，猜不到。但服务端代码里写着这个文件名——先把 `app.py` 读出来，
再顺着 `FLAG_FILE` 去找。
</details>

## 提交

拿到 `flag{...}` 即可。参考解法见 `solve.py`，完整思路见 `WP.md`。

## 出题人备注（不要在选手环境里泄露）

- 预期链路：`?file=....//app.py` → 读源码 → 取 `FLAG_FILE` 常量 → `?file=data/flag_9f8a3c1d.txt`
- 干扰项：`/data` 直接访问返回 403；`data/meta.json` 里的 `admin_token` 是假的，指向不了 flag
- flag 文件在 `instance/data/flag_9f8a3c1d.txt`，启动时自动生成，改 `app.py` 里 `FLAG` 常量即可换题
- 通关后推荐修复方式：`realpath` 之后校验前缀，或改成白名单文件名映射
