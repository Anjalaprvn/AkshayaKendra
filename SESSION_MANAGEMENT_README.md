# Session Management System - Implementation Guide

## Overview
This document describes the comprehensive session management system implemented across the entire Akshaya Django web application.

## Key Components

### 1. Custom Decorators (`akshaya/decorators.py`)
A set of reusable decorators for authentication and authorization:

#### Available Decorators:

- **`@login_required(allowed_types=None)`**
  - Checks if user is logged in
  - Optionally restricts access by user type
  - Usage examples:
    ```python
    @login_required()  # Allow any logged-in user
    @login_required(['user'])  # Allow only users
    @login_required(['staff', 'admin'])  # Allow staff and admin
    ```

- **`@admin_required`**
  - Shortcut for admin-only views
  - Equivalent to `@login_required(['admin'])`

- **`@staff_required`**
  - Shortcut for staff-only views
  - Equivalent to `@login_required(['staff'])`

- **`@user_required`**
  - Shortcut for regular user views
  - Equivalent to `@login_required(['user'])`

- **`@guest_only`**
  - For views accessible only to non-logged-in users
  - Used for login and registration pages
  - Redirects logged-in users to their home page

### 2. Session Variables

The application uses consistent session variables across all views:

- **`user_id`**: Stores the ID of the logged-in user/staff/admin
- **`user_type`**: Stores the user type ('user', 'staff', or 'admin')

### 3. Session Configuration (`akshaya/settings.py`)

```python
# Session expires after 24 hours
SESSION_COOKIE_AGE = 86400  # 24 hours in seconds

# Update session on every request to maintain activity
SESSION_SAVE_EVERY_REQUEST = True

# Keep session even after browser closes (for 24 hours)
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# Security settings
SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access
SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
```

### 4. Login & Logout

#### Login View (`login/views.py`)
- **URL**: `/login/login/`
- **Decorator**: `@guest_only`
- **Functionality**:
  - Authenticates username and password
  - Creates session variables (`user_id`, `user_type`)
  - Redirects to appropriate home page based on user type

#### Logout View (`login/views.py`)
- **URL**: `/login/logout/`
- **Functionality**:
  - Clears all session data using `request.session.flush()`
  - Redirects to main page
  - Shows success message

## Protected Views by Module

### User Module (`user/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `register_user` | `@guest_only` | User registration |
| `user_profile` | `@user_required` | View user profile |
| `edit_profile` | `@user_required` | Edit user profile |

### Staff Module (`staff/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `register_staff` | `@admin_required` | Add new staff |
| `view_staff` | `@admin_required` | View all staff |
| `view_staff_detail` | `@login_required(['admin', 'staff'])` | View staff details |
| `staffProfile` | `@staff_required` | Staff profile |
| `editstaff_form` | `@admin_required` | Edit staff |
| `delete_staff` | `@admin_required` | Delete staff |
| `check_username` | `@admin_required` | AJAX username check |

### Temp/Dashboard Module (`temp/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `mainpage` | None | Public main page |
| `admin_home` | `@admin_required` | Admin dashboard |
| `staff_home` | `@staff_required` | Staff dashboard |
| `user_home` | `@user_required` | User dashboard |
| `my_profile` | `@staff_required` | Staff profile view |
| `view_rejected_applications` | `@admin_required` | View rejected apps |

### Service Module (`service/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `add_service` | `@admin_required` | Add new service |
| `service_adminview` | `@admin_required` | View all services (admin) |
| `userservice_view` | `@login_required()` | View services (all users) |
| `singleservicebyadmin` | `@admin_required` | View single service |
| `view_editservice` | `@admin_required` | Edit service form |
| `edit_service` | `@admin_required` | Save service edits |
| `delete_service` | `@admin_required` | Delete service |

### Feedback Module (`feedback/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `post_feedback` | `@user_required` | Submit feedback |
| `view_feedback` | `@login_required(['admin', 'staff'])` | View all feedback |
| `view_userfeedback` | `@user_required` | View own feedback |

### Payment Module (`payment/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `postpaymentbyuser` | `@user_required` | Make payment |
| `receipt` | `@user_required` | View receipt |
| `viewAllPaymentByAdmin` | `@admin_required` | View all payments |
| `viewAllPaymentByUser` | `@user_required` | View own payments |

### Requested Service Module (`requested_service/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `post_serviceRequest` | `@user_required` | Submit service request |
| `viewallrequestsbystaff` | `@staff_required` | View pending requests |
| `appled_requests` | `@user_required` | View own applications |
| `view_request_detail` | `@login_required(['admin', 'staff'])` | View request details |
| `reject_request` | `@staff_required` | Reject request |
| `upload_documents` | `@user_required` | Upload documents |
| `view_request_document_detail` | `@login_required()` | View document details |
| `edit_request_document` | `@staff_required` | Edit document |
| `delete_request_document` | `@staff_required` | Delete document |
| `view_reason` | `@user_required` | View rejection reason |
| `track_application_status` | `@user_required` | Track application |
| `edit_rejected_application` | `@user_required` | Reapply rejected app |
| `admin_view_requests` | `@admin_required` | Admin view all requests |

### Accepted Service Module (`accepted_service/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `accept_request` | `@staff_required` | Accept request |
| `commited_work` | `@staff_required` | View committed work |
| `view_completed_work` | `@staff_required` | View completed work |
| `complete_request` | `@staff_required` | Mark as completed |
| `reject_request` | `@staff_required` | Reject committed work |
| `view_committed_application` | `@staff_required` | View committed details |

### Output Document Module (`output_document/views.py`)
| View | Decorator | Purpose |
|------|-----------|---------|
| `post_document` | `@staff_required` | Upload output document |
| `downloadOutputDoc` | `@user_required` | Download documents |
| `viewAllDocByStaff` | `@staff_required` | View all documents |
| `viewdocformbystaff` | `@staff_required` | View document form |
| `view_uploaded_files_staff` | `@staff_required` | View uploaded files |
| `view_document_detail` | `@staff_required` | View document details |
| `edit_document` | `@staff_required` | Edit document |
| `delete_document` | `@staff_required` | Delete document |
| `view_uploaded_file` | `@staff_required` | View/Download file |

## How Session Management Works

### Login Flow
```
1. User visits /login/login/
2. @guest_only checks if already logged in → redirects if yes
3. User submits credentials
4. System validates credentials
5. On success:
   - request.session['user_id'] = u_id
   - request.session['user_type'] = tp
   - Redirect to appropriate home page
6. On failure:
   - Show error message
```

### Protected View Access Flow
```
1. User requests protected view
2. Decorator checks session variables
3. If not logged in → redirect to /login/login/
4. If wrong user type → redirect to appropriate home
5. If authorized → execute view function
```

### Logout Flow
```
1. User clicks logout link (/login/logout/)
2. request.session.flush() clears all session data
3. Success message displayed
4. Redirect to main page (/)
```

## Security Features

1. **Session Validation**: Every protected view validates session before execution
2. **Type-Based Authorization**: Different user types have different access levels
3. **Automatic Redirects**: Unauthorized access redirects to login or appropriate page
4. **HttpOnly Cookies**: JavaScript cannot access session cookies
5. **CSRF Protection**: SameSite cookie policy prevents cross-site attacks
6. **Session Timeout**: Sessions expire after 24 hours of inactivity

## Best Practices

1. **Always use decorators** for protected views instead of manual session checks
2. **Use appropriate decorator** based on required access level
3. **Never expose sensitive data** in session variables
4. **Always use HTTPS in production** (set `SESSION_COOKIE_SECURE = True`)
5. **Test session timeout** to ensure proper user experience

## Testing Session Management

### Test Login
```python
# Test successful login
POST /login/login/ with valid credentials
→ Should create session and redirect

# Test failed login
POST /login/login/ with invalid credentials
→ Should show error message

# Test already logged in
Visit /login/login/ while logged in
→ Should redirect to home page
```

### Test Protected Views
```python
# Test unauthorized access
Visit any protected view without login
→ Should redirect to /login/login/

# Test wrong user type
Login as 'user', visit staff-only view
→ Should redirect to /temp/user_home/
```

### Test Logout
```python
# Test logout
Visit /login/logout/ while logged in
→ Should clear session and redirect to /
→ Should show success message
```

## Troubleshooting

### Issue: Session not persisting
**Solution**: Check `SESSION_SAVE_EVERY_REQUEST` is `True` in settings

### Issue: User redirected unexpectedly
**Solution**: Verify correct decorator is used and user_type matches

### Issue: Session expires too quickly
**Solution**: Adjust `SESSION_COOKIE_AGE` in settings

### Issue: Logout not working
**Solution**: Ensure `request.session.flush()` is called

## Migration from Old Session Code

The old code had inconsistent session checking:
```python
# OLD - Manual checking (inconsistent)
user_id = request.session.get('user_id')
if not user_id:
    return redirect('/login/login/')
```

New code uses decorators:
```python
# NEW - Decorator (consistent)
@user_required
def my_view(request):
    user_id = request.session.get('user_id')
    # No need for manual check
```

## Additional Notes

- All session-related errors are redirected to appropriate pages
- Session variables are consistent: `user_id` and `user_type`
- Decorators handle all authorization logic centrally
- No manual session checks needed in view functions
- Session state is maintained across requests

## Support

For issues or questions about session management, check:
1. This documentation
2. `akshaya/decorators.py` for decorator implementations
3. `login/views.py` for login/logout logic
4. `akshaya/settings.py` for session configuration
