#!/bin/bash
# Script để chạy ứng dụng Road Crack Detection

echo "🚀 Road Crack Detection System"
echo "=============================="

# Kiểm tra port 8000
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ Port 8000 đang được sử dụng"
    echo "💡 Hãy dừng các ứng dụng khác hoặc sử dụng port khác"
    exit 1
fi

echo "✅ Port 8000 khả dụng"
echo "🔧 Đang khởi động ứng dụng..."

# Chạy ứng dụng
cd "$(dirname "$0")"
uvicorn app:app --host 0.0.0.0 --port 8000 &
APP_PID=$!

echo "✅ Ứng dụng đã khởi động (PID: $APP_PID)"
echo ""
echo "🌐 Truy cập ứng dụng:"
echo "   • Trang chủ: http://localhost:8000/"
echo "   • Upload ảnh: http://localhost:8000/predict"
echo "   • API Docs: http://localhost:8000/docs"
echo "   • Health Check: http://localhost:8000/health"
echo ""
echo "📋 Tính năng đã triển khai:"
echo "   ✅ Logging nâng cao với cấu trúc JSON"
echo "   ✅ Hệ thống cache thông minh"
echo "   ✅ Cấu hình tập trung qua YAML"
echo "   ✅ .gitignore toàn diện"
echo "   ✅ Dockerfile multi-stage"
echo "   ✅ Docker Compose setup"
echo ""
echo "🔄 Để dừng ứng dụng: kill $APP_PID"
echo "💡 Để chạy nền: ./run.sh &"
