# Deploy to Render

1. Upload this folder to a GitHub repository.
2. Sign in to Render with your GitHub account.
3. Choose `New +` -> `Blueprint`.
4. Select the repository that contains this project.
5. Render will detect `render.yaml`, create the web service and Postgres database, run migrations, seed demo posts, and build static files.

After deploy:

- the blog opens at the public `onrender.com` URL Render gives you;
- admin panel is at `/admin/`;
- create or reset an admin with Render Shell:

```bash
python manage.py createsuperuser
```
