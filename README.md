# 🛡️ Django Request Management Backend with OTP Authentication

This is a Django-based backend application designed for managing user authentication (via email/password and SMTP OTP service) and request creation functionality. It features a secure registration/login system, OTP-based verification, profile management, and CRUD operations on user requests.



## 🚀 Features

- 🔐 **User Authentication**
  - Email + Password Registration & Login
  - OTP-based login via SMTP
  - Forgot & Reset Password via OTP
  - Token-based Authentication (JWT with refresh)

- 👤 **User Profile**
  - View and update profile
  - Change password

- 📄 **Request Management**
  - Create, update, cancel, and view requests


## 🛠️ Tech Stack

- **Backend Framework:** Django (with Django REST Framework)
- **Authentication:** Custom authentication using JWT and SMTP-based OTP
- **Database:** PostgreSQL / SQLite (configurable)
- **Email Service:** SMTP (for OTPs)
- **Token Management:** Simple JWT



## 📁 API Endpoints

### 🔐 Authentication & User Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/register/` | Register a new user |
| `POST` | `/verify-otp/` | Verify OTP for account activation |
| `POST` | `/login/` | Login using email and password |
| `POST` | `/login-otp/` | Login using OTP |
| `POST` | `/request-login-otp/` | Request OTP for login |
| `POST` | `/resend-otp/` | Resend OTP during registration or login |
| `POST` | `/token/refresh/` | Refresh JWT access token |
| `POST` | `/forgot-password/` | Send OTP to reset password |
| `POST` | `/reset-password/` | Reset password using OTP |
| `GET`  | `/profile/` | Get logged-in user's profile |
| `PUT`  | `/profile/update/` | Update logged-in user's profile |
| `PUT`  | `/change-password/` | Change password for logged-in user |

### 👥 Admin & Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/admin/users/` | List all users (admin only) |

### 📄 Request Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/requests/` | Get all requests by the logged-in user |
| `POST` | `/api/requests/create/` | Create a new request |
| `PUT`  | `/api/requests/update/<int:request_id>/` | Update a request by ID |
| `DELETE` | `/api/requests/cancel/<int:request_id>/` | Cancel a request by ID |

