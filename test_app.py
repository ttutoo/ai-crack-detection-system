#!/usr/bin/env python3
"""
Script để test ứng dụng Road Crack Detection
"""
import sys
import os

# Thêm thư mục hiện tại vào Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test các import cơ bản"""
    try:
        print("🔍 Đang test imports...")

        # Test FastAPI
        from fastapi import FastAPI
        print("✅ FastAPI imported")

        # Test TensorFlow
        import tensorflow as tf
        print(f"✅ TensorFlow imported: {tf.__version__}")

        # Test các dependencies khác
        import numpy as np
        print(f"✅ NumPy imported: {np.__version__}")

        from PIL import Image
        print("✅ Pillow imported")

        # Test cấu hình
        from config import config
        app_name = config.get("app.name")
        print(f"✅ Config loaded: {app_name}")

        # Test logger
        from utils.logger import logger
        print("✅ Logger imported")

        # Test cache
        from utils.cache import cache_manager
        print("✅ Cache manager imported")

        # Test model predictor
        from models.predictor import CrackDetector
        print("✅ CrackDetector imported")

        print("\n🎉 Tất cả imports đều thành công!")
        return True

    except Exception as e:
        print(f"❌ Lỗi import: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_app():
    """Test ứng dụng FastAPI"""
    try:
        print("\n🔍 Đang test ứng dụng FastAPI...")
        from app import app

        # Kiểm tra các routes
        routes = []
        for route in app.routes:
            if hasattr(route, 'path'):
                routes.append(route.path)

        print(f"✅ Ứng dụng FastAPI có {len(routes)} routes: {routes}")
        return True

    except Exception as e:
        print(f"❌ Lỗi khi test ứng dụng: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Bắt đầu test ứng dụng Road Crack Detection")
    print("=" * 50)

    success = True
    success &= test_imports()
    success &= test_app()

    print("=" * 50)
    if success:
        print("🎉 Dự án sẵn sàng để chạy!")
        print("💡 Chạy: uvicorn app:app --host 0.0.0.0 --port 8000")
    else:
        print("❌ Có lỗi trong dự án, cần khắc phục trước khi chạy")
