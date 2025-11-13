#!/usr/bin/env python3
"""
Django Project Bootstrapper - Production Ready
===============================================
Creates Django projects with:
- Multi-tenant or Single-tenant architecture
- Automatic dependency management
- Starter kit cloning
- Environment configuration
- Deployment ready (Vercel, Railway, etc.)
"""

import os
import sys
import json
import venv
import shutil
import subprocess
from pathlib import Path
from typing import Optional, Dict, List

# ============================================================================
# COLORS & UI
# ============================================================================

class Colors:
    END = '\033[0m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    HEADER = '\033[95m'
    YELLOW = '\033[93m'

def log(msg: str, symbol: str = "➡️", color: str = ""):
    """Enhanced logging with colors"""
    print(f"{color}{symbol} {msg}{Colors.END}")

def success(msg: str):
    log(msg, "✅", Colors.GREEN)

def error(msg: str):
    log(msg, "❌", Colors.RED)

def warning(msg: str):
    log(msg, "⚠️", Colors.YELLOW)

def info(msg: str):
    log(msg, "💡", Colors.CYAN)

def header(msg: str):
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*60}")
    print(f"{msg:^60}")
    print(f"{'='*60}{Colors.END}\n")

# ============================================================================
# CONFIGURATION TEMPLATES
# ============================================================================

MULTI_TENANT_PACKAGES = [
    "redis==6.4.0",
    "celery==5.5.3",
    "Django==5.2.7",
    "pillow==11.3.0",
    "gunicorn==23.0.0",
    "sentry-sdk==2.42.0",
    "cloudinary==1.44.1",
    "whitenoise==6.11.0",
    "django-redis==6.0.0",
    "python-dotenv==1.1.1",
    "django-anymail==12.0",
    "django-sesame==3.2.3",
    "django-unfold==0.68.0",
    "django-tenants==3.9.0",
    "dj-database-url==2.3.0",
    "django-allauth==65.12.1",
    "psycopg2-binary==2.9.11",
    "django-extensions==3.2.3",
    "paddle-python-sdk==1.11.0",
    "django-cors-headers==4.9.0",
    "djangorestframework==3.16.1",
    "django-celery-results==2.6.0",
    "djangorestframework-simplejwt==5.5.1",
]

SINGLE_TENANT_PACKAGES = [
    "Django==5.2.7",
    "gunicorn==23.0.0",
    "whitenoise==6.11.0",
    "python-dotenv==1.1.1",
    "dj-database-url==2.3.0",
    "psycopg2-binary==2.9.11",
    "django-allauth==65.12.1",
    "django-extensions==3.2.3",
    "django-cors-headers==4.9.0",
    "djangorestframework==3.16.1",
    "djangorestframework-simplejwt==5.5.1",
]

OPTIONAL_PACKAGES = {
    "monitoring": ["sentry-sdk==2.42.0"],
    "payment": ["paddle-python-sdk==1.11.0"],
    "redis": ["django-redis==6.0.0", "redis==6.4.0"],
    "admin": ["django-unfold==0.68.0", "django-admin-interface==0.30.1"],
    "celery": ["celery==5.5.3", "django-celery-results==2.6.0", "redis==6.4.0"],
    "cloudinary": ["cloudinary==1.44.1", "django-cloudinary-storage==0.3.0", "pillow==11.3.0"],
}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def run_command(cmd: List[str], cwd: Optional[Path] = None, check: bool = True, capture: bool = False):
    """Run shell command with proper error handling"""
    try:
        if capture:
            result = subprocess.run(cmd, cwd=cwd, check=check, capture_output=True, text=True)
            return result.stdout
        else:
            subprocess.run(cmd, cwd=cwd, check=check)
    except subprocess.CalledProcessError as e:
        error(f"Command failed: {' '.join(cmd)}")
        if hasattr(e, 'stderr') and e.stderr:
            print(e.stderr)
        raise

def check_python():
    """Verify Python installation"""
    log("Checking Python installation...")
    try:
        result = subprocess.run(
            ["python3", "--version"],
            check=True,
            capture_output=True,
            text=True
        )
        version = result.stdout.strip()
        success(f"Found {version}")
        
        # Check if version is 3.11+
        import re
        match = re.search(r'(\d+)\.(\d+)', version)
        if match:
            major, minor = int(match.group(1)), int(match.group(2))
            if major < 3 or (major == 3 and minor < 11):
                error("Python 3.11 or higher is required")
                sys.exit(1)
    except subprocess.CalledProcessError:
        error("Python3 not found. Please install Python 3.11 or higher.")
        sys.exit(1)

def get_env_bin(env_path: Path, tool: str) -> str:
    """Get path to virtualenv executable"""
    if os.name == "nt":  # Windows
        return str(env_path / "Scripts" / f"{tool}.exe")
    return str(env_path / "bin" / tool)

# ============================================================================
# PROJECT CONFIGURATION
# ============================================================================

class ProjectConfig:
    def __init__(self):
        self.name: str = ""
        self.is_multi_tenant: bool = False
        self.venv_name: str = "venv"
        self.venv_path: Optional[Path] = None
        self.packages: List[str] = []
        self.optional_features: Dict[str, bool] = {}
        self.deployment_target: str = ""
        self.use_starter_kit: bool = False
        self.starter_kit_path: Optional[Path] = None

    def prompt_config(self):
        """Interactive configuration"""
        header("PROJECT CONFIGURATION")
        
        # Project name
        self.name = input("📦 Enter project name (default: my_django_project): ").strip()
        if not self.name:
            self.name = "my_django_project"
        
        # Clean project name
        self.name = self.name.replace("-", "_").replace(" ", "_").lower()
        success(f"Project name: {self.name}")
        
        # Architecture choice
        print("\n🏗️  Choose architecture:")
        print("1. Multi-tenant (for SaaS with multiple clients)")
        print("2. Single-tenant (standard Django app)")
        choice = input("Enter choice (1/2, default: 2): ").strip() or "2"
        self.is_multi_tenant = choice == "1"
        success(f"Architecture: {'Multi-tenant' if self.is_multi_tenant else 'Single-tenant'}")
        
        # Starter kit
        print("\n📋 Do you want to use a starter kit?")
        use_kit = input("Use starter kit? (y/n, default: n): ").strip().lower()
        if use_kit in ('y', 'yes'):
            self.use_starter_kit = True
            kit_path = input("Enter path to starter kit (or press Enter to skip): ").strip()
            if kit_path and Path(kit_path).exists():
                self.starter_kit_path = Path(kit_path)
                success(f"Will clone from: {self.starter_kit_path}")
            else:
                warning("Invalid path, will create from scratch")
                self.use_starter_kit = False
        
        # Optional features
        self._prompt_features()
        
        # Deployment target
        print("\n🚀 Deployment target:")
        print("1. Vercel")
        print("2. Railway")
        print("3. Heroku")
        print("4. Docker")
        print("5. Generic/Local")
        deploy = input("Enter choice (1-5, default: 1): ").strip() or "1"
        deploy_map = {"1": "vercel", "2": "railway", "3": "heroku", "4": "docker", "5": "generic"}
        self.deployment_target = deploy_map.get(deploy, "vercel")
        success(f"Deployment: {self.deployment_target}")

    def _prompt_features(self):
        """Prompt for optional features"""
        print("\n🔧 Optional features (y/n for each):")
        
        features = {
            "redis": "Caching with Redis",
            "monitoring": "Error tracking (Sentry)",
            "payment": "Payment processing (Paddle)",
            "admin": "Enhanced admin interface (Unfold)",
            "celery": "Background tasks (Celery + Redis)",
            "cloudinary": "Image/media storage (Cloudinary)",
        }
        
        for key, description in features.items():
            choice = input(f"  • {description}? (y/n): ").strip().lower()
            self.optional_features[key] = choice in ('y', 'yes')
        
        # Build package list
        if self.is_multi_tenant:
            self.packages = MULTI_TENANT_PACKAGES.copy()
        else:
            self.packages = SINGLE_TENANT_PACKAGES.copy()
        
        # Add optional packages
        for feature, enabled in self.optional_features.items():
            if enabled and feature in OPTIONAL_PACKAGES:
                self.packages.extend(OPTIONAL_PACKAGES[feature])
        
        # Remove duplicates
        self.packages = list(set(self.packages))

# ============================================================================
# VIRTUAL ENVIRONMENT
# ============================================================================

def create_virtualenv(config: ProjectConfig) -> Path:
    """Create and configure virtual environment"""
    header("VIRTUAL ENVIRONMENT SETUP")
    
    venv_name = input(f"Enter virtualenv name (default: {config.venv_name}): ").strip()
    if venv_name:
        config.venv_name = venv_name
    
    env_path = Path(config.venv_name)
    
    if env_path.exists():
        warning(f"Virtual environment '{config.venv_name}' already exists")
        choice = input("Delete and recreate? (y/n): ").strip().lower()
        if choice in ('y', 'yes'):
            shutil.rmtree(env_path)
        else:
            info("Using existing virtualenv")
            return env_path
    
    log(f"Creating virtual environment '{config.venv_name}'...")
    venv.EnvBuilder(with_pip=True, clear=True).create(env_path)
    success("Virtual environment created")
    
    # Upgrade pip
    pip = get_env_bin(env_path, "pip")
    log("Upgrading pip, setuptools, wheel...")
    run_command([pip, "install", "--upgrade", "pip", "setuptools", "wheel"])
    
    return env_path

# ============================================================================
# DEPENDENCY MANAGEMENT
# ============================================================================

def install_dependencies(config: ProjectConfig):
    """Install all dependencies"""
    header("INSTALLING DEPENDENCIES")
    
    pip = get_env_bin(config.venv_path, "pip")
    
    # Install Django first
    log("Installing Django...")
    run_command([pip, "install", "Django==5.2.7"])
    
    # Install all packages
    if config.packages:
        log(f"Installing {len(config.packages)} packages...")
        for package in config.packages:
            log(f"  • {package}")
        
        run_command([pip, "install"] + config.packages)
        success("All dependencies installed")
    
    # Freeze requirements
    log("Freezing requirements...")
    freeze_output = run_command([pip, "freeze"], capture=True)
    Path("requirements.txt").write_text(freeze_output)
    success("requirements.txt created")

def create_pyproject_toml(config: ProjectConfig):
    """Create pyproject.toml"""
    log("Creating pyproject.toml...")
    
    pyproject = {
        "project": {
            "name": config.name,
            "version": "0.1.0",
            "description": f"Django {'multi-tenant SaaS' if config.is_multi_tenant else 'application'}",
            "readme": "README.md",
            "requires-python": ">=3.11",
            "dependencies": config.packages,
        }
    }
    
    # Write using TOML format manually (avoid external dependency)
    content = f"""
        [project]
        name = "{config.name}"
        version = "0.1.0"
        description = "Django {'multi-tenant SaaS' if config.is_multi_tenant else 'application'}"
        readme = "README.md"
        requires-python = ">=3.11"
        dependencies = [
    """
    for pkg in config.packages:
        content += f'    "{pkg}",\n'
    content += "]\n"
    
    Path("pyproject.toml").write_text(content)
    success("pyproject.toml created")

# ============================================================================
# PROJECT CREATION
# ============================================================================

def create_django_project(config: ProjectConfig):
    """Create Django project structure"""
    header("CREATING DJANGO PROJECT")
    
    if Path(config.name).exists():
        warning(f"Project directory '{config.name}' already exists")
        return
    
    if config.use_starter_kit and config.starter_kit_path:
        log(f"Cloning starter kit from {config.starter_kit_path}...")
        shutil.copytree(config.starter_kit_path, config.name, ignore=shutil.ignore_patterns(
            '__pycache__', '*.pyc', '*.pyo', 'venv', '.env', 'db.sqlite3', 'staticfiles*'
        ))
        success("Starter kit cloned")
    else:
        python = get_env_bin(config.venv_path, "python")
        log(f"Creating new Django project '{config.name}'...")
        run_command([python, "-m", "django", "startproject", config.name, "."])
        success("Django project created")

def create_apps(config: ProjectConfig):
    """Create Django apps based on architecture"""
    header("CREATING DJANGO APPS")
    
    python = get_env_bin(config.venv_path, "python")
    
    apps = ["accounts"]
    if config.is_multi_tenant:
        apps.extend(["organizations", "core"])
    
    for app in apps:
        app_path = Path(app)
        if app_path.exists():
            warning(f"App '{app}' already exists, skipping")
            continue
        
        log(f"Creating app: {app}")
        run_command([python, "manage.py", "startapp", app])
    
    success(f"Created {len(apps)} apps")

# ============================================================================
# CONFIGURATION FILES
# ============================================================================

def create_env_file(config: ProjectConfig):
    """Create .env.example"""
    log("Creating .env.example...")
    
    env_content = f"""
        # Django Configuration
        DJANGO_SECRET_KEY=your-secret-key-here-change-in-production
        DEBUG=True
        ALLOWED_HOSTS=localhost,127.0.0.1

        # Database (PostgreSQL recommended for production)
        DATABASE_URL=postgres://user:password@localhost:5432/{config.name}_db

        # Frontend
        FRONTEND_DOMAIN=http://localhost:3000
        CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

        # Email (Production)
        # BREVO_API_KEY=your-brevo-api-key
        # DEFAULT_FROM_EMAIL=noreply@yourdomain.com

        # Production
        # HOST_DOMAIN=yourdomain.com
        # COOKIE_DOMAIN=yourdomain.com
    """
    
    if config.optional_features.get("redis"):
        env_content += """
            # Redis
            REDIS_URL=redis://localhost:6379/0
        """
    
    if config.optional_features.get("cloudinary"):
        env_content += """
            # Cloudinary
            CLOUDINARY_URL=cloudinary://api_key:api_secret@cloud_name
        """
    
    if config.optional_features.get("payment"):
        env_content += """
            # Paddle
            PADDLE_API_KEY=your-paddle-api-key
            PADDLE_WEBHOOK_KEY=your-paddle-webhook-key
            PADDLE_SANDBOX=true
        """
    
    if config.optional_features.get("monitoring"):
        env_content += """
            # Sentry
            SENTRY_DSN=your-sentry-dsn
        """
    
    if config.is_multi_tenant:
        env_content += """
            # Multi-tenant
            PUBLIC_SCHEMA_NAME=public
            TENANT_TEMPLATE_SCHEMA=template_org
        """
    
    Path(".env.example").write_text(env_content)
    
    # Create actual .env
    if not Path(".env").exists():
        shutil.copy(".env.example", ".env")
        warning("Created .env - CHANGE SECRET_KEY before production!")

def create_gitignore():
    """Create comprehensive .gitignore"""
    log("Creating .gitignore...")
    
    gitignore = """
        # Python
        __pycache__/
        *.py[cod]
        *.pyo
        *.pyd
        .Python
        *.so
        *.egg
        *.egg-info/
        dist/
        build/

        # Virtual environments
        venv/
        env/
        ENV/

        # Django
        *.sqlite3
        db.sqlite3
        /media
        /staticfiles
        /staticfiles_build
        local_settings.py

        # Environment
        .env
        .env.*
        !.env.example

        # IDEs
        .vscode/
        .idea/
        *.swp
        *.swo
        *~

        # OS
        .DS_Store
        Thumbs.db

        # Logs
        *.log
        logs/

        # Testing
        .coverage
        htmlcov/
        .pytest_cache/

        # Deployment
        *.pem
        *.key
    """
    Path(".gitignore").write_text(gitignore)

def create_build_script(config: ProjectConfig):
    """Create build.sh for deployment"""
    log("Creating build.sh...")
    
    build_script = f"""
        #!/bin/bash
        set -e

        echo "🚀 Building {config.name}..."

        # Upgrade pip
        python -m pip install --upgrade pip setuptools wheel

        # Install dependencies
        echo "📦 Installing dependencies..."
        python -m pip install -r requirements.txt

        # Run migrations
        echo "🔄 Running migrations..."
        python manage.py makemigrations --noinput
        python manage.py migrate --noinput
    """
    
    if config.is_multi_tenant:
        build_script += """
            # Migrate all tenants
            echo "🏢 Migrating tenant schemas..."
            python manage.py migrate_schemas --shared --noinput
        """
    
    build_script += """
        # Collect static files
        echo "📦 Collecting static files..."
        python manage.py collectstatic --noinput --clear

        # Create superuser (ignore if exists)
        echo "👤 Creating superuser..."
        python manage.py createsuperuser --noinput || echo "Superuser already exists"

        echo "✅ Build complete!"
    """
    
    Path("build.sh").write_text(build_script)
    os.chmod("build.sh", 0o755)

def create_deployment_configs(config: ProjectConfig):
    """Create deployment configuration files"""
    log(f"Creating {config.deployment_target} configuration...")
    
    if config.deployment_target == "vercel":
        vercel_config = {
            "version": 2,
            "builds": [
                {
                    "src": f"{config.name}/wsgi.py",
                    "use": "@vercel/python",
                    "config": {
                        "maxLambdaSize": "15mb",
                        "runtime": "python3.12"
                    }
                },
                {
                    "src": "build.sh",
                    "use": "@vercel/static-build",
                    "config": {
                        "distDir": "staticfiles_build"
                    }
                }
            ],
            "routes": [
                {
                    "src": "/(.*)",
                    "dest": f"{config.name}/wsgi.py"
                }
            ]
        }
        Path("vercel.json").write_text(json.dumps(vercel_config, indent=2))
    
    elif config.deployment_target == "docker":
        dockerfile = f"""
            FROM python:3.12-slim

            WORKDIR /app

            # Install dependencies
            COPY requirements.txt .
            RUN pip install --no-cache-dir -r requirements.txt

            # Copy project
            COPY . .

            # Run migrations and collect static
            RUN python manage.py collectstatic --noinput

            # Run server
            CMD ["gunicorn", "{config.name}.wsgi:application", "--bind", "0.0.0.0:8000"]
        """
        Path("Dockerfile").write_text(dockerfile)
        
        docker_compose = f"""
            version: '3.8'

            services:
            web:
                build: .
                ports:
                - "8000:8000"
                environment:
                - DATABASE_URL=postgres://postgres:postgres@db:5432/{config.name}
                - REDIS_URL=redis://redis:6379/0
                depends_on:
                - db
                - redis
            
            db:
                image: postgres:15
                environment:
                - POSTGRES_DB={config.name}
                - POSTGRES_PASSWORD=postgres
                volumes:
                - postgres_data:/var/lib/postgresql/data
            
            redis:
                image: redis:7-alpine

            volumes:
            postgres_data:
        """
        Path("docker-compose.yml").write_text(docker_compose)

def create_readme(config: ProjectConfig):
    """Create comprehensive README"""
    log("Creating README.md...")
    
    readme = f"""
        # {config.name}

        {'Multi-tenant SaaS application' if config.is_multi_tenant else 'Django application'} built with Django {next(p.split('==')[1] for p in config.packages if p.startswith('Django=='))}.

        ## Features

        - 🔐 Authentication with Django Allauth
        - 🎨 Modern UI with Tailwind CSS
        - 📊 RESTful API with Django REST Framework
        {'- 🏢 Multi-tenant architecture with django-tenants' if config.is_multi_tenant else ''}
        {'- 🔄 Background tasks with Celery' if config.optional_features.get('celery') else ''}
        {'- 📦 Caching with Redis' if config.optional_features.get('redis') else ''}
        {'- 💳 Payment processing with Paddle' if config.optional_features.get('payment') else ''}
        {'- 📈 Error tracking with Sentry' if config.optional_features.get('monitoring') else ''}

        ## Quick Start

        ### 1. Setup Virtual Environment

        ```bash
        # Activate virtualenv
        {"source " + config.venv_name + "/bin/activate" if os.name != "nt" else config.venv_name + "\\Scripts\\activate"}

        # Install dependencies
        pip install -r requirements.txt
        ```

        ### 2. Configure Environment

        ```bash
        # Copy environment template
        cp .env.example .env

        # Edit .env and set your values
        # IMPORTANT: Change DJANGO_SECRET_KEY!
        ```

        ### 3. Run Migrations

        ```bash
        # Create database tables
        python manage.py migrate
    """
    
    if config.is_multi_tenant:
        readme += """
            # Create public schema
            python manage.py migrate_schemas --shared
        """
    
    readme += """
        # Create superuser
        python manage.py createsuperuser
        ```

        ### 4. Start Development Server

        ```bash
        python manage.py runserver
        ```

        Visit http://127.0.0.1:8000

        ## Project Structure

        ```
        {config.name}/
        ├── {config.name}/          # Main project settings
        ├── accounts/               # User authentication
    """
    
    if config.is_multi_tenant:
        readme += """
        ├── organizations/          # Tenant management
        ├── core/                   # Core tenant functionality
    """
    
    readme += f"""
        ├── requirements.txt        # Python dependencies
        ├── pyproject.toml         # Project metadata
        ├── build.sh               # Deployment build script
        ├── .env.example           # Environment template
        └── README.md              # This file

        ## Deployment

        ### {config.deployment_target.title()}

    """
    
    if config.deployment_target == "vercel":
        readme += """
            1. Install Vercel CLI: `npm i -g vercel`
            2. Deploy: `vercel --prod`
            3. Set environment variables in Vercel dashboard
        """
    elif config.deployment_target == "docker":
        readme += """
            1. Build: `docker-compose build`
            2. Run: `docker-compose up`
            3. Visit http://localhost:8000
        """
    
    readme += """
        ## Environment Variables

        See `.env.example` for all required variables.

        ## Development

        ```bash
        # Run tests
        python manage.py test

        # Create new app
        python manage.py startapp myapp

        # Make migrations
        python manage.py makemigrations

        # Shell access
        python manage.py shell
        ```

        ## License

        MIT
    """
    
    Path("README.md").write_text(readme)

# ============================================================================
# UPDATE COMMAND
# ============================================================================

def create_update_script(config: ProjectConfig):
    """Create update script for managing dependencies"""
    log("Creating update_dependencies.py...")
    
    update_script = '''#!/usr/bin/env python3
    """
    Dependency Update Script
    ========================
    Updates project dependencies and regenerates config files.

    Usage:
        python update_dependencies.py          # Update all packages
        python update_dependencies.py --check  # Check for updates only
    """

    import subprocess
    import sys
    from pathlib import Path

    def run(cmd):
        subprocess.run(cmd, shell=True, check=True)

    def update_deps():
        print("🔄 Updating dependencies...")
        
        # Update pip
        run("pip install --upgrade pip setuptools wheel")
        
        # Update all packages
        run("pip list --outdated --format=json | python -c \\"import json,sys; [print(x['name']) for x in json.load(sys.stdin)]\\" | xargs -n1 pip install -U")
        
        # Freeze new requirements
        with open("requirements.txt", "w") as f:
            subprocess.run(["pip", "freeze"], stdout=f)
        
        print("✅ Dependencies updated!")
        print("📝 requirements.txt regenerated")

    def check_updates():
        print("🔍 Checking for updates...")
        run("pip list --outdated")

    if __name__ == "__main__":
        if "--check" in sys.argv:
            check_updates()
        else:
            update_deps()
    '''
    
    Path("update_dependencies.py").write_text(update_script)
    os.chmod("update_dependencies.py", 0o755)

# ============================================================================
# MAIN WORKFLOW
# ============================================================================

def main():
    """Main bootstrapper workflow"""
    try:
        # Header
        header("DJANGO PROJECT BOOTSTRAPPER v3.0")
        print(f"{Colors.CYAN}Production-ready Django projects in minutes{Colors.END}\n")
        
        # Check requirements
        check_python()
        
        # Get configuration
        config = ProjectConfig()
        config.prompt_config()
        
        # Create virtualenv
        config.venv_path = create_virtualenv(config)
        
        # Install dependencies
        install_dependencies(config)
        create_pyproject_toml(config)
        
        # Create project
        create_django_project(config)
        create_apps(config)
        
        # Create config files
        create_env_file(config)
        create_gitignore()
        create_build_script(config)
        create_deployment_configs(config)
        create_readme(config)
        create_update_script(config)
        
        # Final summary
        header("SETUP COMPLETE! 🎉")
        print(f"{Colors.GREEN}Project: {config.name}")
        print(f"Architecture: {'Multi-tenant' if config.is_multi_tenant else 'Single-tenant'}")
        print(f"Virtualenv: {config.venv_path}")
        print(f"Deployment: {config.deployment_target}{Colors.END}\n")
        
        print(f"{Colors.BOLD}Next steps:{Colors.END}")
        if os.name == "nt":
            print(f"  1. {config.venv_path}\\Scripts\\activate")
        else:
            print(f"  1. source {config.venv_path}/bin/activate")
        print(f"  2. Edit .env (change SECRET_KEY!)")
        print(f"  3. python manage.py migrate")
        print(f"  4. python manage.py createsuperuser")
        print(f"  5. python manage.py runserver\n")
        
        print(f"{Colors.CYAN}📚 Read README.md for detailed instructions{Colors.END}\n")
        
    except KeyboardInterrupt:
        error("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        error(f"\nFailed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()