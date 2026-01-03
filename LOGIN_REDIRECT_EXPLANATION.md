# Login Button Redirect Issue - Explanation & Fix

## The Issue

When clicking the "Login" button on the main page (`http://127.0.0.1:8000/`), you were being redirected directly to the admin home page instead of seeing the login form.

## Why This Happened

This is actually **expected behavior** due to the session management system we implemented:

1. **You were already logged in** from a previous session
2. The `@guest_only` decorator on the login view detected your active session
3. It automatically redirected you to your appropriate home page based on your user type (admin/staff/user)

### How `@guest_only` Works

```python
@guest_only
def login(request):
    # If user is already logged in (has active session)
    # → Redirect to their home page
    # Otherwise, show login form
```

This prevents logged-in users from accessing the login page again, which is a security best practice.

## The Solution

### Option 1: Logout First (Immediate Fix)

Visit the logout URL to clear your session:
```
http://127.0.0.1:8000/login/logout/
```

Then you can login again normally.

### Option 2: Use the Updated Main Page (Permanent Fix)

I've updated the main page (`mainpage.html`) to show different buttons based on login status:

#### When Logged Out:
- ✅ Shows "Login" button → Goes to login page
- ✅ Shows "Register" button → Goes to registration page

#### When Logged In:
- ✅ Shows "Dashboard" button → Goes to your dashboard (admin/staff/user home)
- ✅ Shows "Logout" button → Clears session and returns to main page

## What Changed in the Main Page

### Navigation Bar:
```django
{% if request.session.user_id %}
  <!-- User is logged in -->
  <a href="/temp/admin_home/">Dashboard</a>  <!-- or staff/user home -->
  <a href="{% url 'logout' %}">Logout</a>
{% else %}
  <!-- User is not logged in -->
  <a href="/login/login/">Login</a>
  <a href="/user/register_user/">Register</a>
{% endif %}
```

### Footer:
```django
{% if request.session.user_id %}
  <a href="{% url 'logout' %}">Logout</a>
{% else %}
  <a href="/login/login/">Login</a>
  <a href="/user/register_user/">Register</a>
{% endif %}
```

## How to Test

1. **Visit main page**: `http://127.0.0.1:8000/`

2. **If you see "Dashboard" and "Logout" buttons**:
   - You're currently logged in
   - Click "Logout" to clear your session
   - The page will refresh showing "Login" and "Register" buttons

3. **Click "Login"**:
   - Now you'll see the login form (not redirected)
   - Enter credentials and login

4. **After logging in**:
   - You're redirected to appropriate dashboard
   - Main page now shows "Dashboard" and "Logout" buttons

## Understanding Session State

### Session Variables:
- `request.session['user_id']` - Stores the logged-in user's ID
- `request.session['user_type']` - Stores the user type ('admin', 'staff', or 'user')

### Session Lifecycle:
1. **Login** → Creates session (sets user_id and user_type)
2. **Active** → Session persists across page visits (24 hours)
3. **Logout** → Destroys session (clears all data)

## Best Practices

### For Users:
- Always logout when finished using the system
- Use the logout button (don't just close browser)
- If redirected unexpectedly, check if you're already logged in

### For Developers:
- Session state is checked on every protected page
- `@guest_only` decorator prevents re-login
- Always provide visible logout option
- Show different UI based on login status

## Additional Features

### Smart Navigation:
The main page now intelligently shows:
- **Guest users**: Login/Register options
- **Logged-in users**: Dashboard access and Logout option
- **User type-specific**: Correct dashboard link (admin/staff/user)

### Logout Confirmation:
```javascript
onclick="return confirm('Are you sure you want to logout?');"
```
Prevents accidental logouts.

## Troubleshooting

### Issue: Still redirected to home page when clicking Login
**Solution**: Clear your browser cache or use logout link

### Issue: "Dashboard" button not appearing
**Solution**: Refresh the page after logging in

### Issue: Session not clearing
**Solution**: 
1. Visit `/login/logout/` directly
2. Clear browser cookies
3. Restart development server

## Summary

✅ **Login redirect is working correctly** - it prevents logged-in users from accessing login page again

✅ **Main page updated** - shows appropriate buttons based on login status

✅ **Logout functionality** - always available when logged in

✅ **Better UX** - users can see their login status and access appropriate pages

The system is now smarter and more user-friendly!
