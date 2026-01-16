# 🔐 QUICK REFERENCE GUIDE

## 🚀 Getting Started (5 Minutes)

### 1️⃣ Create Admin Account
```bash
python init_admin.py
# Enter: username, email, password
```

### 2️⃣ Start Application
```bash
python run.py
# Visit: http://localhost:5000
```

### 3️⃣ Login
- URL: `http://localhost:5000/auth/login`
- Use credentials from step 1

### 4️⃣ Start Using!
- Dashboard at: `/`
- Admin panel at: `/auth/users`

---

## 👥 User Roles at a Glance

| Role | Can Do | Best For |
|------|--------|----------|
| **Admin** 👨‍💼 | Everything | System admins |
| **Analyst** 📊 | View, Parse, Upload, Search, Export | HR Analysts |
| **Recruiter** 🎯 | View, Parse, Upload, Search | Recruiters |
| **Viewer** 👁️ | View, Search, Stats Only | Stakeholders |

---

## 🔑 Key Endpoints

### Public (No Login Required)
- `POST /auth/register` - Create new account
- `POST /auth/login` - Login with credentials

### Protected (Login Required)
- `GET /` - Dashboard
- `POST /upload` - Upload CV
- `POST /parse/<id>` - Parse CV
- `GET /cv/<id>` - View CV
- `GET /search` - Search CVs
- `DELETE /delete/<id>` - Delete CV
- `GET /stats` - Statistics

### Admin Only
- `GET /auth/users` - User management
- `POST /auth/users/<id>/role` - Change role
- `POST /auth/users/<id>/activate` - Activate user
- `POST /auth/users/<id>/deactivate` - Deactivate user

---

## 🔒 Password Requirements

✅ Minimum 8 characters  
✅ Can use: Upper, lower, numbers, special chars  
✅ Examples: `SecurePass123`, `MyCV2024!`  

❌ Don't use: Password123, admin123, 12345678  

---

## 📚 Documentation Files

| File | What | For Whom |
|------|------|----------|
| **SECURITY_GUIDE.md** | Features & Best Practices | Everyone |
| **AUTHENTICATION_SETUP.md** | Setup & Configuration | Admins |
| **DEVELOPER_GUIDE.md** | Technical Details | Developers |
| **README.md** | Project Overview | Everyone |

---

## ⚙️ Configuration

### Required for Production
```bash
export SECRET_KEY='your-unique-key-here'
```

### Optional
```bash
export FLASK_ENV='production'
export DATABASE_PATH='/path/to/cvs.db'
```

---

## 🎯 Common Tasks

### Create New User (Admin)
1. Login as admin
2. Go to `/auth/users`
3. Click "Create User"
4. Fill form and submit

### Change User Role (Admin)
1. Go to `/auth/users`
2. Select new role from dropdown
3. Role updates automatically (AJAX)

### Change Your Password
1. Go to `/auth/profile`
2. Fill in old and new password
3. Click "Update Password"

### Deactivate User (Admin)
1. Go to `/auth/users`
2. Find user in table
3. Click "Deactivate" button
4. User cannot login until reactivated

---

## 🐛 Troubleshooting

### Can't Login
- ✅ Check username is correct
- ✅ Check password is correct
- ✅ Check user is not deactivated
- ✅ Check account was created

### "Permission Denied"
- ✅ Check your role
- ✅ Check if role has permission
- ✅ Ask admin to upgrade role

### Session Expired
- ✅ Sessions last 24 hours
- ✅ Login again to continue

### Database Locked
- ✅ Restart application
- ✅ Ensure only one instance running

---

## 🔐 Security Checklist

Before Production Deployment:

- [ ] SECRET_KEY set in environment
- [ ] HTTPS enabled
- [ ] Admin password is strong
- [ ] Database backups configured
- [ ] Rate limiting enabled (optional)
- [ ] All tests pass
- [ ] Documentation reviewed

---

## 📱 Access Control Matrix

```
Feature                Admin  Analyst  Recruiter  Viewer
─────────────────────────────────────────────────────────
View CVs               ✅     ✅        ✅        ✅
Search CVs             ✅     ✅        ✅        ✅
View Statistics        ✅     ✅        ✅        ✅
Upload CVs             ✅     ✅        ✅        ❌
Parse CVs              ✅     ✅        ✅        ❌
Export Data            ✅     ✅        ❌        ❌
Delete CVs             ✅     ❌        ❌        ❌
Manage Users           ✅     ❌        ❌        ❌
Change User Roles      ✅     ❌        ❌        ❌
```

---

## 🔗 Important URLs

```
Login:            http://localhost:5000/auth/login
Register:         http://localhost:5000/auth/register
Dashboard:        http://localhost:5000/
Profile:          http://localhost:5000/auth/profile
User Management:  http://localhost:5000/auth/users
Upload CV:        http://localhost:5000/upload
Search:           http://localhost:5000/search
Statistics:       http://localhost:5000/stats
CVs List:         http://localhost:5000/cvs
```

---

## 🛠️ Technical Details

### Password Hashing
- Algorithm: PBKDF2-SHA256
- Iterations: 100,000
- Salt: 32 bytes (random per user)
- Storage: Salt + Hash (128 hex chars)

### Session Management
- Duration: 24 hours
- Cookies: HTTPONLY, SAMESITE=Lax
- Storage: Server-side (Flask session)
- Auto-cleanup: After expiration

### Database
- Type: SQLite
- Tables: 2 (cvs + users)
- Location: cvs.db
- Backup: Regular backups recommended

---

## 📝 Database Schema

### users Table
```sql
user_id INTEGER PRIMARY KEY
username TEXT UNIQUE
email TEXT UNIQUE
password_hash TEXT
role TEXT (admin|analyst|recruiter|viewer)
created_at TIMESTAMP
last_login TIMESTAMP
is_active BOOLEAN (1|0)
```

### Indexes
```sql
idx_username ON users(username)
idx_email ON users(email)
idx_role ON users(role)
```

---

## 🎓 User Role Permissions Detail

### Admin (Level 3)
- ✅ view_cvs
- ✅ parse_cvs
- ✅ upload_cvs
- ✅ search_cvs
- ✅ delete_cvs
- ✅ manage_users
- ✅ view_stats
- ✅ export_data

### Analyst (Level 2)
- ✅ view_cvs
- ✅ parse_cvs
- ✅ upload_cvs
- ✅ search_cvs
- ✅ view_stats
- ✅ export_data

### Recruiter (Level 2)
- ✅ view_cvs
- ✅ parse_cvs
- ✅ upload_cvs
- ✅ search_cvs
- ✅ view_stats

### Viewer (Level 1)
- ✅ view_cvs
- ✅ search_cvs
- ✅ view_stats

---

## 🚀 Performance Tips

1. **Use Viewer Role** for read-only access (lighter permissions)
2. **Deactivate Unused Accounts** to keep user list clean
3. **Regular Backups** to ensure data safety
4. **Monitor Session Activity** via last_login field
5. **Enable Logging** in production

---

## 🆘 Support Contacts

- **Setup Issues**: See `AUTHENTICATION_SETUP.md`
- **Security Questions**: See `SECURITY_GUIDE.md`
- **Development Help**: See `DEVELOPER_GUIDE.md`
- **Code**: Check `app/auth/` directory

---

## ✅ Implementation Status

✅ Authentication System: Complete  
✅ Role-Based Access Control: Complete  
✅ User Management Interface: Complete  
✅ Documentation: Complete  
✅ Security: Production-Ready  
✅ Testing: Ready  

---

## 🎉 You're All Set!

Your CV Parsing System is secure and ready to use! 

**Start here**: `python init_admin.py`

---

**Quick Reference v1.0** | Last Updated: January 16, 2026
