# VK视频下载器 v2.0

一个功能强大的VK视频下载工具集，支持从 vkvideo.ru 和 vk.com 下载视频。

## 🎉 v2.0 新功能

### 1. 🎯 默认最高画质
- **自动选择最高质量**：不指定质量参数时，自动选择可用的最高画质
- **智能质量检测**：自动识别视频的所有可用质量选项
- **质量优先级**：按照 4K → 2K → 1080p → 720p → 480p → 360p → 240p 的顺序选择

### 2. 📊 增强的可视化进度条
- **实时进度显示**：显示下载百分比、当前速度、已下载大小、总文件大小
- **预计剩余时间**：智能计算并显示 ETA（预计完成时间）
- **动态速度监控**：实时显示下载速度变化
- **美观的进度条**：使用 yt-dlp 的原生进度显示，信息更丰富

### 3. 🔧 整合的文件结构
- **两文件架构**：`vk_downloader_core.py`（核心功能）+ `vk_downloader.py`（用户界面）
- **模块化设计**：核心功能与用户界面分离，便于维护和扩展
- **简化使用**：用户只需关注主程序文件，核心功能自动加载

## ✨ 核心特性

- 🎬 支持从 vkvideo.ru 和 vk.com 下载视频
- 🔧 URL验证和格式转换工具
- 📊 支持多种视频质量：240p, 360p, 480p, 720p, 1080p, 1440p, 2160p (4K)
- 📥 实时下载进度显示（增强版）
- 🛡️ 健壮的错误处理和重试机制
- 🎯 智能文件名生成
- 💻 命令行和交互式两种使用模式
- ✅ 下载文件完整性验证
- 🔄 多种下载策略和工具集成

## 📋 系统要求

- Python 3.6+
- Windows, macOS, 或 Linux

## 🚀 安装

1. 克隆或下载此项目：
```bash
git clone <repository-url>
cd vk-video-downloader
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

## 📖 使用方法

### 🥇 推荐方法：使用整合版下载器

**v2.0 版本的主要改进，现在更简单易用：**

```bash
# 基本下载（自动选择最高画质）
python vk_downloader.py https://vkvideo.ru/video881172306_456239120

# 指定质量下载
python vk_downloader.py https://vkvideo.ru/video881172306_456239120 -q 720

# 自定义输出文件名
python vk_downloader.py https://vkvideo.ru/video881172306_456239120 -o "我的视频.mp4"

# 交互式模式（推荐新手使用）
python vk_downloader.py --interactive

# 查看视频信息（不下载）
python vk_downloader.py --info https://vkvideo.ru/video881172306_456239120
```

### 🔧 直接使用 yt-dlp

如果您更喜欢直接使用 yt-dlp：

```bash
# 安装 yt-dlp
pip install yt-dlp

# 基本下载（自动最高质量）
yt-dlp "https://vkvideo.ru/video881172306_456239120"

# 指定质量
yt-dlp -f "best[height<=720]" "https://vkvideo.ru/video881172306_456239120"

# 列出可用格式
yt-dlp -F "https://vkvideo.ru/video881172306_456239120"
```

### 🛠️ URL工具（独立使用）

```bash
# URL验证
python vk_url_tools.py validate https://vkvideo.ru/video881172306_456239120

# URL格式转换
python vk_url_tools.py convert https://vkvideo.ru/video881172306_456239120

# 生成下载命令
python vk_url_tools.py commands https://vkvideo.ru/video881172306_456239120
```

### 作为Python模块使用

```python
from vk_video_downloader import VKVideoDownloader

# 创建下载器实例
downloader = VKVideoDownloader()

# 下载视频
try:
    output_file = downloader.download_video(
        url="https://vkvideo.ru/video881172306_456239025",
        output_path="my_video.mp4",
        quality="720"  # 可选，不指定则自动选择最高质量
    )
    print(f"下载完成: {output_file}")
except Exception as e:
    print(f"下载失败: {e}")
```

## 🔧 命令行参数

| 参数 | 描述 | 示例 |
|------|------|------|
| `url` | VK视频URL | `https://vkvideo.ru/video881172306_456239025` |
| `-q, --quality` | 指定视频质量 | `-q 720` |
| `-o, --output` | 输出文件路径 | `-o "视频.mp4"` |
| `-t, --timeout` | 请求超时时间（秒） | `-t 60` |
| `-i, --interactive` | 启动交互模式 | `--interactive` |
| `--no-banner` | 不显示程序横幅 | `--no-banner` |
| `--help` | 显示帮助信息 | `--help` |

## 🎯 支持的URL格式

- `https://vkvideo.ru/video<owner_id>_<video_id>`
- `https://vk.com/video<owner_id>_<video_id>`

示例：
- `https://vkvideo.ru/video881172306_456239025`
- `https://vk.com/video-12345678_987654321`

## 📊 支持的视频质量

| 质量 | 分辨率 | 描述 |
|------|--------|------|
| 240p | 426×240 | 低质量 |
| 360p | 640×360 | 标清 |
| 480p | 854×480 | 标清+ |
| 720p | 1280×720 | 高清 |
| 1080p | 1920×1080 | 全高清 |
| 1440p | 2560×1440 | 2K |
| 2160p | 3840×2160 | 4K |

## 🛠️ 高级功能

### 批量下载
```python
from vk_video_downloader import VKVideoDownloader

urls = [
    "https://vkvideo.ru/video881172306_456239025",
    "https://vkvideo.ru/video881172306_456239026",
    "https://vkvideo.ru/video881172306_456239027",
]

downloader = VKVideoDownloader()

for url in urls:
    try:
        output_file = downloader.download_video(url)
        print(f"✅ 下载完成: {output_file}")
    except Exception as e:
        print(f"❌ 下载失败 {url}: {e}")
```

### 自定义配置
```python
from vk_video_downloader import VKVideoDownloader

# 创建自定义配置的下载器
downloader = VKVideoDownloader(timeout=60)

# 获取视频信息（不下载）
video_info = downloader.get_video_info("https://vkvideo.ru/video881172306_456239025")
print(f"视频标题: {video_info['title']}")
print(f"可用质量: {list(video_info['files'].keys())}")

# 获取最佳质量URL
quality, url = downloader.get_best_quality_url(video_info)
print(f"最佳质量: {quality}p")
print(f"下载链接: {url}")
```

## ⚠️ 常见问题

### 1. 下载失败
**可能原因：**
- 网络连接问题
- 视频不存在或已被删除
- 视频需要登录才能访问
- 视频被地区限制

**解决方案：**
- 检查网络连接
- 确认视频URL是否正确
- 尝试在浏览器中打开视频链接

### 2. 下载速度慢
**解决方案：**
- 检查网络连接质量
- 尝试在网络较好的时间段下载
- 使用较低的视频质量

### 3. 文件损坏
**解决方案：**
- 重新下载视频
- 检查磁盘空间是否充足
- 尝试下载到不同的目录

## 🔒 法律声明

本工具仅供学习和研究使用。请遵守相关法律法规和网站服务条款：

- 仅下载您有权访问的内容
- 尊重版权和知识产权
- 不要用于商业用途
- 遵守当地法律法规

## 📝 更新日志

### v1.0.0
- 初始版本发布
- 支持基本的视频下载功能
- 多种质量选择
- 进度显示和错误处理

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者和用户！
# TaolusmVK
