# GitHub Push Instructions

Run these commands from the parent folder that contains this project.

```bash
cd enterprise-sales-revenue-analytics-lakehouse
git init -b main
git add .
git commit -m "Initial lakehouse analytics platform"
```

Create an empty GitHub repository named `enterprise-sales-revenue-analytics-lakehouse`, then connect and push:

```bash
git remote add origin https://github.com/<your-user>/enterprise-sales-revenue-analytics-lakehouse.git
git push -u origin main
```

If you already initialized locally and need to verify the remote:

```bash
git remote -v
git status
```

Do not create this project as a branch of another repo. It should have its own `.git` folder and its own GitHub remote.
