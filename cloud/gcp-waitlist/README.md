# CoTerm-1 零域名 · 月费 \$0 GCP 众筹预热部署指南

> **适用场景**：暂时没有独立域名，希望立刻拥有 **免费 HTTPS 官网 + 真实可用的众筹开售邮件预约（Waitlist）**，并且日后买到域名后可一键绑定。

---

## 架构概览（100% 落在 GCP Always Free 免费额度内）

```text
访客浏览器
  ├─ 方案 A（最快）：GitHub Pages (https://ghkjgod.github.io/CoTerm-1/)
  └─ 方案 B（更短品牌域名）：GCP Firebase Hosting (https://<你的项目ID>.web.app)
         │
         │  HTTPS POST /api/subscribe（同源免跨域，或 CORS 白名单）
         ▼
  GCP Cloud Run (coterm-waitlist, min-instances=0, 256Mi, 200万次/月免费)
         ├──► Cloud Firestore Native（1 GiB / 日 2万写 / 5万读免费，邮箱 SHA-256 去重）
         └──► Secret Manager（存放 ADMIN_EXPORT_TOKEN，供你随时导出 CSV 名单）
```

### 为什么这套方案最适合没买域名时的众筹预热？
1. **\$0 成本**：Cloud Run 闲置缩容到 `0` 不计费；Firestore / Firebase Hosting / GitHub Pages 均在免费额度内。
2. **无需自购域名和证书**：立刻获得 Google 自动签发 HTTPS 的 `https://<project-id>.web.app`（比 `github.io` 更像独立官网，且自带全球 CDN），以后买了 `coterm.dev` 只需在 Firebase Hosting 控制台一键加 Custom Domain。
3. **真实蓄水能力**：在 Crowd Supply 官方 Pre-launch 页面批下来之前，就能直接开始收集对 Standard / 4G Add-on / Dev Kit 感兴趣的用户邮箱，随时一条 `curl` 导出 CSV。

---

## 3 分钟一键部署（直接在浏览器 GCP Cloud Shell 执行，电脑无需装 `gcloud`）

1. 打开 **[https://shell.cloud.google.com](https://shell.cloud.google.com)**（登录你的 Google Cloud 账号，若还没有项目，在顶部新建一个例如 `coterm-1` 的项目，项目 ID 会成为 `https://coterm-1.web.app`）。
2. 在 Cloud Shell 终端里复制执行：

```bash
git clone https://github.com/ghkjgod/CoTerm-1.git
cd CoTerm-1/cloud/gcp-waitlist
PROJECT_ID="你的GCP项目ID" bash deploy.sh
```

脚本会自动完成：
- 开启 Cloud Run / Cloud Build / Artifact Registry / Firestore / Secret Manager API；
- 创建 `us-central1` 免费区 Firestore 数据库；
- 自动生成 48 位随机管理导出密钥并写入 Secret Manager；
- 编译并部署 `coterm-waitlist` Cloud Run 服务，最后打印出 `https://coterm-waitlist-xxxx.a.run.app` 地址。

3. **开启免费 `.web.app` 官网（推荐，和 API 同源免改代码）**：

```bash
npx firebase-tools login --no-localhost
npx firebase-tools deploy --only hosting --project "你的GCP项目ID"
```

完成后直接访问 **`https://<你的GCP项目ID>.web.app`**，官网展示和邮件订阅即刻全部可用！

> 如果你更想把访客留在 GitHub Pages（`https://ghkjgod.github.io/CoTerm-1/`），只需把第 2 步输出的 `SERVICE_URL` 填进仓库 `docs/index.html` 里的 `COTERM_WAITLIST_API` 常量后 `git push` 即可。

---

## 随时导出订阅邮箱 CSV（众筹上线前通知用）

在 GCP Cloud Shell 里运行：

```bash
TOKEN=$(gcloud secrets versions access latest --secret=coterm-waitlist-admin-token)
URL=$(gcloud run services describe coterm-waitlist --region=us-central1 --format='value(status.url)')
curl -H "Authorization: Bearer $TOKEN" "$URL/api/export.csv" -o coterm1-waitlist.csv
```

## 后续买到独立域名后的无缝升级
- 在 Firebase Hosting 控制台点击 **Add custom domain**，把 DNS A/TXT 记录填进去即可自动签发 HTTPS 证书；
- 配合免费的 **Cloudflare Email Routing** 建一个 `hello@你的域名` 邮箱用于对接 Crowd Supply 审核和海外媒体；
- Crowd Supply 官方 Pre-launch 页批下来后，把 `docs/index.html` 的主按钮直接换为 Crowd Supply Pre-launch 链接，把此前收集的 CSV 邮箱导流过去即可。
