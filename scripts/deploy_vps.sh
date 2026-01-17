#!/bin/bash
# ============================================
# HealthLens VPS Deployment Script
# For Ubuntu 22.04 / Debian
# ============================================

set -e  # Exit on any error

echo "🏥 HealthLens Deployment Script"
echo "================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration - UPDATE THESE
DOMAIN=""  # Leave empty if no domain yet
APP_DIR="/opt/healthlens"
DB_NAME="healthlens"
DB_USER="healthlens"
DB_PASS=$(openssl rand -hex 16)

# Step 1: System Updates
echo -e "${YELLOW}[1/9] Updating system packages...${NC}"
sudo apt update && sudo apt upgrade -y

# Step 1.5: Add Swap (Crucial for Micro instances)
# check if swap exists, if not create 2GB swap
if [ $(swapon --show | wc -l) -eq 0 ]; then
    echo -e "${YELLOW}[1.5/9] Creating 2GB Swap file for stability...${NC}"
    sudo fallocate -l 2G /swapfile
    sudo chmod 600 /swapfile
    sudo mkswap /swapfile
    sudo swapon /swapfile
    echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
    echo "✓ Swap created"
fi

# Step 2: Install dependencies
echo -e "${YELLOW}[2/9] Installing dependencies...${NC}"
sudo apt install -y python3 python3-pip python3-venv nginx postgresql postgresql-contrib certbot python3-certbot-nginx git ufw

# Step 3: Configure Firewall
echo -e "${YELLOW}[3/8] Configuring firewall...${NC}"
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw --force enable

# Step 4: Setup PostgreSQL
echo -e "${YELLOW}[4/8] Setting up PostgreSQL database...${NC}"
sudo -u postgres psql -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASS';" 2>/dev/null || true
sudo -u postgres psql -c "CREATE DATABASE $DB_NAME OWNER $DB_USER;" 2>/dev/null || true
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;"

# Step 5: Clone repository
echo -e "${YELLOW}[5/8] Cloning HealthLens repository...${NC}"
sudo mkdir -p $APP_DIR
sudo chown $USER:$USER $APP_DIR
cd $APP_DIR

if [ -d ".git" ]; then
    git pull origin main
else
    git clone https://github.com/vamshikrishnaramasamy/HealthLens.git .
fi

# Step 6: Setup Python environment
echo -e "${YELLOW}[6/8] Setting up Python environment...${NC}"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt
pip install gunicorn

# Step 7: Create environment file
echo -e "${YELLOW}[7/8] Creating environment configuration...${NC}"
SECRET_KEY=$(openssl rand -hex 32)

cat > $APP_DIR/.env << EOF
# Production Environment
SECRET_KEY=$SECRET_KEY
DATABASE_URL=postgresql://$DB_USER:$DB_PASS@localhost:5432/$DB_NAME

# API Keys - UPDATE THESE
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GOOGLE_CLIENT_ID=YOUR_GOOGLE_CLIENT_ID

# Email (Optional)
# SMTP_EMAIL=your-email@gmail.com
# SMTP_PASSWORD=your-app-password
EOF

# Step 8: Create systemd service
echo -e "${YELLOW}[8/8] Creating systemd service...${NC}"
sudo tee /etc/systemd/system/healthlens.service > /dev/null << EOF
[Unit]
Description=HealthLens Flask Application
After=network.target postgresql.service

[Service]
User=$USER
Group=$USER
WorkingDirectory=$APP_DIR/backend/src/backend
Environment="PATH=$APP_DIR/venv/bin"
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/gunicorn 'app:create_app()' --bind 127.0.0.1:5001 --workers 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Create nginx config
sudo tee /etc/nginx/sites-available/healthlens > /dev/null << 'EOF'
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# Enable the site
sudo ln -sf /etc/nginx/sites-available/healthlens /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Start services
sudo systemctl daemon-reload
sudo systemctl enable healthlens
sudo systemctl start healthlens
sudo systemctl restart nginx

# Get public IP
PUBLIC_IP=$(curl -s ifconfig.me)

echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}🎉 HealthLens Deployed Successfully!${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo -e "Your app is now running at: ${YELLOW}http://$PUBLIC_IP${NC}"
echo ""
echo -e "${RED}IMPORTANT: Update API keys in $APP_DIR/.env${NC}"
echo "  - GEMINI_API_KEY"
echo "  - GOOGLE_CLIENT_ID"
echo ""
echo "Then restart the service:"
echo "  sudo systemctl restart healthlens"
echo ""
echo "To view logs:"
echo "  sudo journalctl -u healthlens -f"
echo ""
echo -e "${GREEN}Database credentials saved to $APP_DIR/.env${NC}"
