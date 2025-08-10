#!/usr/bin/env python3
"""
VK视频下载器 - 主程序 v2.0

简化的用户界面，调用核心功能模块
支持命令行和交互式两种模式

改进功能：
1. 默认最高画质下载
2. 增强的可视化进度条
3. 整合的文件结构
"""

import os
import sys
import argparse
from pathlib import Path

# 导入核心功能
try:
    from vk_downloader_core import (
        VKVideoDownloader, VKURLTools, VKVideoError, 
        VideoNotFoundError, VideoAccessDeniedError,
        format_file_size, check_ytdlp_available, install_ytdlp
    )
except ImportError as e:
    print(f"❌ 导入核心模块失败: {e}")
    print("请确保 vk_downloader_core.py 文件存在")
    sys.exit(1)


def print_banner():
    """打印程序横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    VK 视频下载器 v2.0                        ║
║                                                              ║
║  🎯 默认最高画质  📊 可视化进度条  🔧 整合架构               ║
║  支持从 vkvideo.ru 下载最高质量的视频                         ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def validate_url(url: str) -> bool:
    """验证URL格式"""
    tools = VKURLTools()
    return tools.validate_url(url)


def interactive_mode():
    """交互模式"""
    print("🎬 欢迎使用VK视频下载器!")
    print("请输入VK视频链接，或输入 'quit' 退出\n")
    
    # 检查yt-dlp
    if not check_ytdlp_available():
        print("⚠️  未检测到yt-dlp，这是推荐的下载工具")
        response = input("是否现在安装yt-dlp? (y/n): ").lower().strip()
        if response in ['y', 'yes', '是']:
            if not install_ytdlp():
                print("❌ yt-dlp安装失败，将使用备用方法")
    
    downloader = VKVideoDownloader()
    
    while True:
        try:
            url = input("📎 视频URL: ").strip()
            
            if url.lower() in ['quit', 'exit', 'q']:
                print("👋 再见!")
                break
            
            if not url:
                continue
            
            if not validate_url(url):
                print("❌ 无效的VK视频URL，请检查链接格式")
                continue
            
            # 显示URL信息
            tools = VKURLTools()
            video_info = tools.get_video_info(url)
            if video_info:
                print(f"📺 视频ID: {video_info['full_id']}")
                print(f"🏷️  类型: {'用户视频' if video_info['is_user_video'] else '群组视频'}")
            
            # 质量选择
            print("\n📊 质量选择:")
            qualities = [
                ('auto', '自动选择最高质量 (推荐)'),
                ('2160', '4K (2160p)'),
                ('1440', '2K (1440p)'),
                ('1080', '全高清 (1080p)'),
                ('720', '高清 (720p)'),
                ('480', '标清+ (480p)'),
                ('360', '标清 (360p)'),
                ('240', '低质量 (240p)')
            ]
            
            for i, (value, desc) in enumerate(qualities, 1):
                print(f"  {i}. {desc}")
            
            while True:
                try:
                    choice = input(f"\n选择质量 (1-{len(qualities)}, 默认为1): ").strip()
                    if not choice:
                        choice = '1'
                    
                    choice_idx = int(choice) - 1
                    if 0 <= choice_idx < len(qualities):
                        selected_quality = None if qualities[choice_idx][0] == 'auto' else qualities[choice_idx][0]
                        quality_desc = qualities[choice_idx][1]
                        print(f"✅ 已选择: {quality_desc}")
                        break
                    else:
                        print(f"❌ 请输入1-{len(qualities)}之间的数字")
                except ValueError:
                    print("❌ 请输入有效的数字")
            
            # 输出文件名
            output_file = input("\n💾 输出文件名 (留空自动生成): ").strip()
            if not output_file:
                output_file = None
            
            print("\n" + "="*70)
            print("🚀 开始下载...")
            
            # 开始下载
            try:
                result_file = downloader.download_video(url, output_file, selected_quality)
                
                # 显示结果
                print(f"\n🎉 下载完成!")
                print(f"📁 文件: {result_file}")
                
                # 尝试获取文件大小
                if os.path.exists(result_file):
                    file_size = os.path.getsize(result_file)
                    print(f"📏 大小: {format_file_size(file_size)}")
                else:
                    # 可能是yt-dlp生成的文件名模式
                    print("📁 文件已保存到当前目录")
                
            except Exception as e:
                print(f"\n❌ 下载失败: {e}")
                
                # 提供建议
                if "yt-dlp" in str(e):
                    print("\n💡 建议:")
                    print("1. 安装yt-dlp: pip install yt-dlp")
                    print("2. 或使用URL工具获取下载命令")
                else:
                    print("\n💡 可能的解决方案:")
                    print("1. 检查网络连接")
                    print("2. 确认视频URL是否正确")
                    print("3. 视频可能需要登录或有地区限制")
            
            print("\n" + "="*70 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 用户取消，再见!")
            break
        except Exception as e:
            print(f"\n❌ 意外错误: {e}")


def show_url_info(url: str):
    """显示URL信息"""
    tools = VKURLTools()
    
    if not tools.validate_url(url):
        print("❌ 无效的VK视频URL")
        return
    
    print("📋 URL信息:")
    
    # 基本信息
    info = tools.get_video_info(url)
    if info:
        print(f"  视频ID: {info['full_id']}")
        print(f"  所有者ID: {info['owner_id']}")
        print(f"  视频ID: {info['video_id']}")
        print(f"  类型: {'用户视频' if info['is_user_video'] else '群组视频'}")
    
    # URL格式
    formats = tools.convert_url_formats(url)
    if formats:
        print(f"\n🔄 可用URL格式:")
        for name, format_url in formats.items():
            print(f"  {name:12}: {format_url}")
    
    # 下载命令
    commands = tools.generate_download_commands(url)
    if commands:
        print(f"\n💻 推荐下载命令:")
        for name, command in commands.items():
            print(f"  {name:15}: {command}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='VK视频下载器 v2.0 - 默认最高画质，增强进度条',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python vk_downloader.py https://vkvideo.ru/video881172306_456239025
  python vk_downloader.py https://vkvideo.ru/video881172306_456239025 -q 720
  python vk_downloader.py https://vkvideo.ru/video881172306_456239025 -o "我的视频.mp4"
  python vk_downloader.py --interactive
  python vk_downloader.py --info https://vkvideo.ru/video881172306_456239025

新功能:
  - 默认自动选择最高画质
  - 增强的可视化进度条显示
  - 整合的文件结构，更易使用
  - 优先使用yt-dlp，成功率更高
        """
    )
    
    parser.add_argument('url', nargs='?', help='VK视频URL')
    parser.add_argument('-q', '--quality', 
                       choices=['240', '360', '480', '720', '1080', '1440', '2160'],
                       help='指定视频质量（默认自动选择最高质量）')
    parser.add_argument('-o', '--output', help='输出文件路径')
    parser.add_argument('-t', '--timeout', type=int, default=30, 
                       help='请求超时时间（秒，默认30）')
    parser.add_argument('-i', '--interactive', action='store_true',
                       help='启动交互模式')
    parser.add_argument('--info', action='store_true',
                       help='显示视频URL信息（不下载）')
    parser.add_argument('--no-banner', action='store_true',
                       help='不显示横幅')
    parser.add_argument('--no-ytdlp', action='store_true',
                       help='不使用yt-dlp（使用备用方法）')
    
    args = parser.parse_args()
    
    # 显示横幅
    if not args.no_banner:
        print_banner()
    
    # 交互模式
    if args.interactive:
        interactive_mode()
        return
    
    # 显示信息模式
    if args.info:
        if not args.url:
            print("❌ 错误: 请提供VK视频URL")
            sys.exit(1)
        show_url_info(args.url)
        return
    
    # 检查URL参数
    if not args.url:
        print("❌ 错误: 请提供VK视频URL")
        print("使用 --help 查看帮助信息")
        print("或使用 --interactive 启动交互模式")
        sys.exit(1)
    
    # 验证URL
    if not validate_url(args.url):
        print("❌ 错误: 无效的VK视频URL")
        print("支持的格式:")
        print("  - https://vkvideo.ru/video<owner_id>_<video_id>")
        print("  - https://vk.com/video<owner_id>_<video_id>")
        sys.exit(1)
    
    try:
        # 检查yt-dlp
        use_ytdlp = not args.no_ytdlp
        if use_ytdlp and not check_ytdlp_available():
            print("⚠️  未检测到yt-dlp，这是推荐的下载工具")
            print("💡 建议运行: pip install yt-dlp")
            
            response = input("是否现在安装yt-dlp? (y/n): ").lower().strip()
            if response in ['y', 'yes', '是']:
                if not install_ytdlp():
                    print("❌ yt-dlp安装失败，将使用备用方法")
                    use_ytdlp = False
            else:
                use_ytdlp = False
        
        # 创建下载器
        downloader = VKVideoDownloader(timeout=args.timeout)
        
        # 显示下载信息
        print(f"🎬 开始处理视频: {args.url}")
        if args.quality:
            print(f"🎯 指定质量: {args.quality}p")
        else:
            print(f"🎯 质量设置: 自动选择最高质量")
        
        # 开始下载
        result_file = downloader.download_video(
            args.url, 
            args.output, 
            args.quality,
            use_ytdlp=use_ytdlp
        )
        
        # 显示结果
        print(f"\n🎉 下载成功!")
        print(f"📁 文件: {result_file}")
        
        # 尝试获取文件大小
        if os.path.exists(result_file):
            file_size = os.path.getsize(result_file)
            print(f"📏 大小: {format_file_size(file_size)}")
        else:
            print("📁 文件已保存到当前目录")
            
    except KeyboardInterrupt:
        print("\n\n👋 用户取消下载")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 下载失败: {e}")
        
        print("\n💡 可能的解决方案:")
        if "yt-dlp" in str(e):
            print("  - 安装yt-dlp: pip install yt-dlp")
            print("  - 或使用 --no-ytdlp 参数尝试备用方法")
        else:
            print("  - 检查网络连接")
            print("  - 确认视频URL是否正确")
            print("  - 视频可能需要登录或有地区限制")
            print("  - 尝试使用 --info 参数查看视频信息")
        
        sys.exit(1)


if __name__ == '__main__':
    main()
