#!/bin/bash

echo "�� Quick AureliaHR Setup"
echo "========================"

# Create .env file
if [ ! -f .env ]; then
    cp env.example .env
    echo "✅ Created .env file"
else
    echo "⚠️  .env file already exists"
fi

# Generate secure keys
echo "🔐 Generating secure keys..."
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
ENCRYPTION_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32)[:32])")

echo "Generated SECRET_KEY: $SECRET_KEY"
echo "Generated ENCRYPTION_KEY: $ENCRYPTION_KEY"

# Update .env file with generated keys
if [[ "$OSTYPE" == "darwin"* ]]; then
    sed -i '' "s/your-super-secret-key-change-in-production-make-it-long-and-random/$SECRET_KEY/" .env
    sed -i '' "s/your-32-character-encryption-key-here/$ENCRYPTION_KEY/" .env
else
    sed -i "s/your-super-secret-key-change-in-production-make-it-long-and-random/$SECRET_KEY/" .env
    sed -i "s/your-32-character-encryption-key-here/$ENCRYPTION_KEY/" .env
fi

echo "✅ Updated .env with secure keys"
echo ""
echo "📋 Next Steps:"
echo "1. Edit .env file and update:"
echo "   - MAIL_USERNAME: your email"
echo "   - MAIL_PASSWORD: your app password"
echo "   - MAIL_FROM: your email"
echo ""
echo "2. Install dependencies:"
echo "   pip install -r requirements.txt"
echo ""
echo "3. Start services:"
echo "   - PostgreSQL: brew services start postgresql"
echo "   - Redis: brew services start redis"
echo "   - Ollama: ollama serve &"
echo ""
echo "4. Run the application:"
echo "   python3 -m uvicorn app.main:app --reload"
echo ""
echo "🎉 Setup complete! Check .env file for your configuration."
