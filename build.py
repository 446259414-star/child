"""
Trae Pet - 打包脚本
使用 PyInstaller 将 Trae Pet 打包为独立的 Windows 可执行文件
"""

import os
import sys
import subprocess

def build_exe():
    """打包应用"""
    print("📦 正在打包 Trae Pet...")
    
    # 确保 PyInstaller 可用
    try:
        subprocess.run(['pyinstaller', '--version'], 
                      capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ PyInstaller 未安装")
        print("   请运行: pip install pyinstaller")
        return
    
    # 打包命令
    cmd = [
        'pyinstaller',
        '--onefile',              # 打包成单个文件
        '--windowed',             # Windows GUI 模式
        '--clean',                # 清理临时文件
        '--name=TraePet',         # 输出文件名
        '--add-data=.;.',         # 包含资源文件
        'trae_pet.py'             # 主程序
    ]
    
    print("   执行:", ' '.join(cmd))
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 打包成功!")
            print(f"   输出目录: {os.path.join('dist', 'TraePet.exe')}")
        else:
            print("❌ 打包失败")
            print(result.stderr)
            
    except Exception as e:
        print(f"❌ 打包出错: {e}")

if __name__ == '__main__':
    build_exe()
