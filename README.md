# Wei-Dong Shao · Academic homepage

双击 `index.html` 预览首页。`publications.html` 是完整论文列表。两页都可离线打开。

## 更新内容

- 个人资料、教育和工作经历在 `_data/profile.yml`。
- 每篇论文对应 `_publications/年份/` 中一个 Markdown 文件。复制已有条目填写，`selected: true` 会将其加入首页。封面可选，使用 `cover` 指定本地图片。
- 样式在 `assets/css/academic.css`。生成器将头像和论文图缩成 WebP。

在仓库根目录运行（首次使用先安装 Python 3 和依赖）：

```powershell
python -m pip install PyYAML Pillow
python _tools/build.py
```

刷新首页核对，再把内容源、生成的 HTML 及缩略图一起提交。
