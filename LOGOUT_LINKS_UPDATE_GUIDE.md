# Quick Reference: Update Logout Links in Templates

## Current Logout Implementation

### URL Pattern
- **Logout URL**: `/login/logout/`
- **Named URL**: `logout`

### How to Use in Templates

#### Option 1: Using Named URL (Recommended)
```html
<a href="{% url 'logout' %}" onclick="return confirm('Are you sure you want to logout?');">
    <i class="fa-solid fa-right-from-bracket"></i> Logout
</a>
```

#### Option 2: Using Direct URL
```html
<a href="/login/logout/" onclick="return confirm('Are you sure you want to logout?');">
    <i class="fa-solid fa-right-from-bracket"></i> Logout
</a>
```

## Templates That May Need Updates

Search for logout links in these template files:

### Admin Templates
- `temp/templates/temp/admin_home.html`
- Any admin navigation/header templates

### Staff Templates
- `temp/templates/temp/staff_home.html`
- `staff/templates/staff/*` (if they have logout links)
- Any staff navigation/header templates

### User Templates
- `temp/templates/temp/user_home.html`
- `user/templates/user/*` (if they have logout links)
- Any user navigation/header templates

## Find & Replace Instructions

### Search for:
```html
href="http://127.0.0.1:8000/"
```
or
```html
href="/"
```
(with logout context)

### Replace with:
```html
href="{% url 'logout' %}"
```
or
```html
href="/login/logout/"
```

## Common Logout Link Patterns

### Pattern 1: Simple Link
```html
<!-- OLD -->
<a href="http://127.0.0.1:8000/">Logout</a>

<!-- NEW -->
<a href="{% url 'logout' %}">Logout</a>
```

### Pattern 2: Link with Icon
```html
<!-- OLD -->
<a href="http://127.0.0.1:8000/">
    <i class="fa-solid fa-right-from-bracket"></i> Logout
</a>

<!-- NEW -->
<a href="{% url 'logout' %}">
    <i class="fa-solid fa-right-from-bracket"></i> Logout
</a>
```

### Pattern 3: Link with Confirmation
```html
<!-- OLD -->
<a href="http://127.0.0.1:8000/" onclick="return confirm('Are you sure you want to logout?');">
    Logout
</a>

<!-- NEW -->
<a href="{% url 'logout' %}" onclick="return confirm('Are you sure you want to logout?');">
    Logout
</a>
```

### Pattern 4: Button Style
```html
<!-- OLD -->
<button onclick="window.location.href='http://127.0.0.1:8000/'">
    Logout
</button>

<!-- NEW -->
<button onclick="window.location.href='{% url 'logout' %}'">
    Logout
</button>
```

## How to Find Logout Links

### Using Command Line (Windows):
```powershell
# Search in all HTML files
Get-ChildItem -Path . -Recurse -Filter "*.html" | Select-String -Pattern "logout" -CaseSensitive
```

### Using Command Line (Linux/Mac):
```bash
# Search in all HTML files
grep -r "logout" --include="*.html" .
```

### Using VS Code:
1. Press `Ctrl+Shift+F` (or `Cmd+Shift+F` on Mac)
2. Search for: `logout` or `Logout`
3. Filter to `*.html` files
4. Review and update each result

## Example: admin_home.html

### Before:
```html
<div class="nav-links">
  <a href="/temp/admin_home/"><i class="fa-solid fa-gauge"></i> Dashboard</a>
  <a href="/service/service_adminview/"><i class="fa-solid fa-gear"></i> Services</a>
  <a href="http://127.0.0.1:8000/" onclick="return confirm('Are you sure you want to logout?');"><i class="fa-solid fa-right-from-bracket"></i> Logout</a>
</div>
```

### After:
```html
<div class="nav-links">
  <a href="/temp/admin_home/"><i class="fa-solid fa-gauge"></i> Dashboard</a>
  <a href="/service/service_adminview/"><i class="fa-solid fa-gear"></i> Services</a>
  <a href="{% url 'logout' %}" onclick="return confirm('Are you sure you want to logout?');"><i class="fa-solid fa-right-from-bracket"></i> Logout</a>
</div>
```

## Verification

After updating, verify:

1. **Click logout link** → Should redirect to main page
2. **Check URL** → Should be `/login/logout/` during redirect
3. **Verify session cleared** → Try accessing protected pages (should redirect to login)
4. **Check message** → Should see "You have been logged out successfully"

## Common Issues

### Issue: 404 Not Found
**Cause**: URL pattern not configured
**Solution**: Ensure `login/url.py` has the logout path

### Issue: Redirect Loop
**Cause**: Logout view not properly clearing session
**Solution**: Verify `request.session.flush()` is called

### Issue: No Confirmation Dialog
**Cause**: JavaScript `onclick` not included
**Solution**: Add `onclick="return confirm('...');"` to anchor tag

## Template Files Priority List

Update these files in order:

1. **High Priority** (Users see these most):
   - `temp/templates/temp/admin_home.html`
   - `temp/templates/temp/staff_home.html`
   - `temp/templates/temp/user_home.html`

2. **Medium Priority** (Navigation templates):
   - Any `*_nav.html` or `*_header.html` files
   - Base templates that include navigation

3. **Low Priority** (Other pages):
   - Profile pages
   - Settings pages
   - Any other pages with logout links

## Testing After Updates

Test logout from:
- [ ] Admin dashboard
- [ ] Staff dashboard
- [ ] User dashboard
- [ ] Profile pages
- [ ] Any custom navigation menus

## Additional Notes

- The logout view now shows a success message
- Sessions are completely cleared (not just user_id)
- Users are redirected to the main page (`/`)
- All session data is destroyed on logout
- No need to clear cache or cookies manually

## Quick Fix Script (Optional)

If you want to automate the replacement in Python:

```python
import os
import re

# Define the path to templates
templates_dir = "path/to/templates"

# Pattern to find
old_pattern = r'href=["\']http://127\.0\.0\.1:8000/["\']'
new_pattern = r'href="{% url \'logout\' %}"'

# Walk through all HTML files
for root, dirs, files in os.walk(templates_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Replace if pattern found
            if re.search(old_pattern, content):
                new_content = re.sub(old_pattern, new_pattern, content)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print(f"Updated: {filepath}")
```

**Note**: Always backup templates before running automated scripts!
