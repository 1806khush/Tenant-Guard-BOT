#!/bin/bash
set -e

echo "🚀 TenantGuard Docker Entrypoint"
echo "=================================="

# Wait for MySQL to be ready
echo "⏳ Waiting for MySQL to be ready..."
max_retries=30
retry_count=0

until python -c "
import mysql.connector
import sys
try:
    conn = mysql.connector.connect(
        host='${MYSQL_HOST}',
        port=${MYSQL_PORT},
        user='${MYSQL_USER}',
        password='${MYSQL_PASSWORD}',
        database='${MYSQL_DATABASE}'
    )
    conn.close()
    print('✅ MySQL is ready!')
    sys.exit(0)
except Exception as e:
    print(f'⏳ MySQL not ready yet: {e}')
    sys.exit(1)
" 2>/dev/null; do
    retry_count=$((retry_count + 1))
    if [ $retry_count -ge $max_retries ]; then
        echo "❌ MySQL is not available after $max_retries attempts"
        exit 1
    fi
    echo "   Attempt $retry_count/$max_retries - retrying in 2 seconds..."
    sleep 2
done

echo ""
echo "✅ Database connection successful!"
echo ""

# Print configuration (with masked secrets)
python -c "from config import config; config.print_config()"

# Check for required API keys
echo "🔑 Checking API keys..."
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  WARNING: OPENAI_API_KEY is not set!"
fi

if [ -z "$PINECONE_API_KEY" ]; then
    echo "⚠️  WARNING: PINECONE_API_KEY is not set!"
fi

echo ""
echo "🌐 Starting Flask application..."
echo "   Host: ${APP_HOST:-0.0.0.0}"
echo "   Port: ${APP_PORT:-5000}"
echo ""

# Execute the main command (passed as arguments to this script)
exec "$@"