# Quadro BOM Analyzer - 积木物料分析器

拍照识别 Quadro / 模块化积木的物料清单 (BOM) 与产品结构。

## 部署步骤

### 1. 注册账号
- [GitHub](https://github.com) - 存放代码
- [Vercel](https://vercel.com) - 免费托管（用 GitHub 账号登录）
- [OpenAI](https://platform.openai.com) - 获取 API Key（需充值 $5）

### 2. 部署到 Vercel
1. 在 GitHub 上创建仓库，上传本项目所有文件
2. 登录 Vercel，点击 "Import Project"，选择刚创建的 GitHub 仓库
3. 在 Vercel 项目设置 → Environment Variables 中添加：
   - Name: `OPENAI_API_KEY`
   - Value: 你的 OpenAI API Key
4. 点击 Deploy，完成！

### 3. 使用
- 手机或电脑打开 Vercel 分配的网址
- 点击拍照或上传积木成品图片
- AI 自动分析并输出物料清单和产品结构图
