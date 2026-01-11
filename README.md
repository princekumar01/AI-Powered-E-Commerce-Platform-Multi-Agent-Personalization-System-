# E-Commerce Platform with AI-Powered Features

A comprehensive e-commerce platform built with React (frontend) and FastAPI (backend), featuring AI-powered product discovery, personalization, feedback analysis, and multi-agent systems for order fulfillment and cart management.

## 🚀 Features

### User Roles & Authentication
- **Customer**: Shop products, manage cart, track orders, view personalized recommendations
- **Admin**: Access feedback analysis dashboard and transaction management
- **Store Manager**: Manage products, inventory, orders, and warehouse operations
- **Security Management**: Monitor security compliance, attack prevention, and audit logs

### AI-Powered Features
- **Product Discovery**: Semantic search with natural language queries
- **Personalization**: Collaborative, content-based, and hybrid recommendation systems
- **Feedback Analysis**: AI-powered sentiment analysis and management insights
- **Cart Management**: Multi-agent cart system with address validation
- **Order Fulfillment**: LangGraph-powered order processing with warehouse allocation
- **Discount System**: Personalized discount orchestration

### Security & Compliance
- **Security Compliance Dashboard**: Real-time monitoring of security checks
- **Attack Prevention**: Threat monitoring and incident management
- **PII & Data Privacy Protection**: Sensitive data monitoring
- **Audit Logs**: Real-time system activity monitoring

## 🛠️ Tech Stack

### Frontend
- **React 18** with TypeScript
- **Vite** for build tooling
- **Tailwind CSS** for styling
- **Radix UI** components
- **Recharts** for data visualization
- **Lucide React** for icons

### Backend
- **FastAPI** with Python 3.9+
- **PostgreSQL** database
- **Redis** for caching and session management
- **LangChain** for AI agents
- **LangGraph** for multi-agent workflows
- **Sentence Transformers** for semantic search
- **Firebase** for notifications (optional)

### AI/ML Components
- **OpenAI GPT** models for analysis
- **HuggingFace Transformers** for embeddings
- **FAISS** for vector similarity search
- **Scikit-learn** for recommendations

## 📋 Prerequisites

Before running this application, ensure you have the following installed:

### System Requirements
- **Python 3.9+**
- **Node.js 18+**
- **PostgreSQL 13+**
- **Redis** (optional, for caching)
- **Git**

### Environment Setup
1. **Python Dependencies**: Install from `requirements.txt`
2. **Node Dependencies**: Install from `frontend/package.json`
3. **Database**: PostgreSQL with ecommerce schema
4. **Environment Variables**: Configure API keys and database connections

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd e-commerce-platform
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### Database Setup
1. **Install PostgreSQL** and create a database:
```sql
CREATE DATABASE ecommerce;
```

2. **Configure Database Connection**:
   - Update connection details in `backend/db__conn/session.py`
   - Default configuration assumes local PostgreSQL

3. **Environment Variables** (create `.env` file):
```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/ecommerce

# Redis (Optional)
REDIS_URL=redis://localhost:6379
REDIS_HOST=localhost
REDIS_PORT=6379

# OpenAI API Key (Required for AI features)
OPENAI_API_KEY=your_openai_api_key_here

# GitHub Token (Optional, for cart system)
GITHUB_TOKEN=your_github_token_here

# Firebase Configuration (Optional, for notifications)
FIREBASE_API_KEY=your_firebase_api_key
FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
FIREBASE_PROJECT_ID=your_project_id
```

#### Run Backend Server
```bash
cd backend
python main.py
```

The backend will start on `http://127.0.0.1:8000`

### 3. Frontend Setup

#### Install Node Dependencies
```bash
cd frontend
npm install
```

#### Configure API Endpoints
Update API base URLs in `frontend/src/services/api.ts` if needed:
```typescript
const API_BASE_URL = 'http://127.0.0.1:8000';
```

#### Run Frontend Development Server
```bash
npm run dev
```

The frontend will start on `http://localhost:5173`

## 🔧 Configuration

### Database Schema
The application uses the following main tables in the `ecommerce` schema:
- `users` - User profiles and authentication
- `auth` - User credentials and roles
- `products` - Product catalog
- `orders_and_purchases` - Order management
- `cart` - Shopping cart data
- `feedback` - Product reviews and ratings
- `user_interactions` - User behavior tracking
- `warehouses` - Warehouse management
- `return_requests` - Return processing

### User Roles Configuration
The system supports four user roles:
- `customer` - Standard shopping users
- `admin` - Administrative access
- `store_manager` - Vendor/store management
- `security_manager` - Security monitoring

### AI Model Configuration
Configure AI models in `backend/fdbk_analysis/llm_config.py`:
```python
DEFAULT_MODEL = "gpt-4"  # or "gpt-3.5-turbo"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
```

## 📱 Usage Guide

### For Customers
1. **Sign Up/Login**: Create account or login with existing credentials
2. **Browse Products**: Use semantic search or browse categories
3. **Add to Cart**: Select products and manage cart
4. **Checkout**: Complete purchase with personalized discounts
5. **Track Orders**: Monitor order status and delivery

### For Admins
1. **Login** with admin credentials
2. **Feedback Analysis**: Access AI-powered analytics dashboard
3. **Transaction Management**: Monitor and manage orders

### For Store Managers
1. **Login** with store manager credentials
2. **Order Management**: Process orders, assign warehouses
3. **Inventory Management**: Monitor stock levels
4. **Return Processing**: Handle customer returns

### For Security Managers
1. **Login** with security credentials
2. **Monitor Dashboards**: View security compliance, attack prevention
3. **Audit Logs**: Review system activities
4. **PII Protection**: Monitor data privacy compliance

## 🔍 API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - User registration
- `GET /auth/validate-role/{user_id}/{role}` - Role validation

### Products
- `POST /api/products/search` - Semantic product search
- `GET /api/products/list` - List all products
- `POST /api/products/details` - Get product details

### Cart & Orders
- `POST /api/cart/add` - Add to cart
- `GET /api/cart/{user_id}` - Get cart contents
- `POST /api/orders/create` - Create order
- `GET /api/orders/customer/{user_id}` - Get user orders

### Personalization
- `POST /api/personalization/recommendations` - Get recommendations
- `POST /api/discounts/available` - Get available discounts

### Store Management
- `GET /api/store-manager/orders` - Get all orders
- `GET /api/store-manager/inventory/{warehouse_id}` - Get warehouse inventory
- `POST /api/store-manager/orders/{order_id}/fulfill` - Fulfill order

### Feedback Analysis
- `POST /analyze/management/{brand}` - Analyze feedback by brand
- `POST /analyze/management/category/{category}` - Analyze feedback by category

## 🧪 Testing

### Test Accounts
Use these test credentials to explore different user roles:

**Customer:**
- Email: customer@example.com
- Password: password123

**Admin:**
- Email: admin@example.com
- Password: admin123

**Store Manager:**
- Email: manager@example.com
- Password: manager123

**Security Manager:**
- Email: security@example.com
- Password: security123

### Sample Data
The application includes sample products, orders, and feedback data for testing.

## 🚀 Deployment

### Production Build
```bash
# Frontend
cd frontend
npm run build

# Backend
cd backend
# Set production environment variables
python main.py
```

### Docker Deployment (Optional)
```dockerfile
# Dockerfile example
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "main.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

**Backend won't start:**
- Check PostgreSQL connection
- Verify environment variables
- Ensure all Python dependencies are installed

**Frontend build fails:**
- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node.js version (18+ required)

**AI features not working:**
- Verify OpenAI API key
- Check internet connection for API calls

**Database connection errors:**
- Ensure PostgreSQL is running
- Verify database credentials
- Check if ecommerce schema exists

### Support
For issues and questions:
1. Check the troubleshooting section above
2. Review the API documentation
3. Create an issue in the repository

---

**Note**: This is a comprehensive e-commerce platform with advanced AI features. Make sure to configure all environment variables and database connections properly before running in production.
