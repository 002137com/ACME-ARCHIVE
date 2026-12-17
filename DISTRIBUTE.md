# 镜像信息

| 项目 | 值 |
| --- | --- |
| 镜像名 | `acme-archive:1.0`（同时打了 `acme-archive:latest`） |
| 容器内端口 | **5000**（`EXPOSE 5000`） |
| 宿主端口 | 默认 **5000**，可改：`-p <宿主端口>:5000` |
| 平台/架构 | `linux/amd64` |
| 镜像体积 | 177 MB（含 python:3.12-slim） |
| 导出 tar | `dist/acme-archive-1.0.tar`（41.3 MB） |
| 健康检查 | `HEALTHCHECK` 已内置，跑 `docker ps` 会显示 `(healthy)` |
| 运行用户 | 非 root，`ctf`（uid 10001） |

## 发给别人：直接用 tar

```bash
# 对方机器上
docker load -i acme-archive-1.0.tar
docker run -d --name acme-archive -p 5000:5000 acme-archive:1.0
# 打开 http://127.0.0.1:5000
```

对方只需要这一个 tar，**不需要源码**。想换端口：`-p 9000:5000`，容器内永远是 5000。

## 有源码的部署方式

```bash
docker build -t acme-archive:1.0 .        # 重新构建
docker run -d -p 5000:5000 acme-archive:1.0
```

或者 compose（宿主端口可用环境变量改）：

```bash
docker compose up -d --build
HOST_PORT=9000 docker compose up -d        # Linux/macOS 换宿主端口
```

## 分发前检查

```bash
docker images acme-archive                 # 确认 tag
docker inspect acme-archive:1.0 --format '{{.Architecture}}/{{.Os}} Exposed={{json .Config.ExposedPorts}}'
# 期望：amd64/linux  Exposed={"5000/tcp":{}}
docker run --rm -d -p 15000:5000 --name probe acme-archive:1.0
python selftest.py http://127.0.0.1:15000  # 13/13 通过
docker rm -f probe
```

## 重新导出 tar

```powershell
docker build -t acme-archive:1.0 .
docker save acme-archive:1.0 -o dist\acme-archive-1.0.tar
```

（`docker save` 走的是 containerd 镜像存储，输出是压缩过的 OCI 层，所以 177 MB 的镜像只有 41 MB 的 tar。）

## 注意

- 镜像里只打包了 `app.py`；档案数据和 flag 是容器启动时由 `ensure_instance()` 在 `/app/instance/` 下现生成的，所以每次起容器都是干净的初始状态。
- 题目就是路径穿越，容器里 flag 文件在 `/app/instance/data/flag_9f8a3c1d.txt`，别把它挂载出来。
- 如果对方用 Windows Docker Desktop，`-p 5000:5000` 直接可用；`docker load` 对 tar 的路径尽量用英文目录，避免个别版本的中文路径问题。
