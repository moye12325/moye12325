# #4 · 个人介绍与动态工作台

2026-12-27。替代旧版项目导览。让不认识 Moye 的人先了解经历、技术、最近在解决的问题和工作习惯，再按提交、开源协作和写作进一步了解。保持海岸题图、中文叙述和 GitHub 原生排版，避免把简历和项目说明重复贴在首页。

1. P01–02：手写 README 负责稳定内容；只在受控注释内替换动态内容，不自动生成个人评价。核对链接和署名，避免推断当前任职。
2. P03–05：先写 `scripts/test_profile.py`，再实现 `scripts/refresh.py`，只用 Python 标准库和 GitHub CLI。运行 `python -m unittest discover -s scripts`；登录 gh 后 `python scripts/refresh.py` 生成 README 和 `assets/activity.svg`，重复执行检查无差异。Actions 定时或手动在 main 同步，仅提交这两处路径。数据异常使本次工作流失败，排查来源后手动重试。
3. P06–08：对照账号公开资料，记录建议。将分支的 GitHub 渲染结果放入未登录个人主页布局，验证明暗、桌面、手机和更窄屏；截图留在仓库之外。提交关联 PR，待确认后再合并、检查首次调度及线上表现。
