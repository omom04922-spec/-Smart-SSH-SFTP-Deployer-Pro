# ⚡ Smart SSH/SFTP Deployer Pro (بوابة النشر الذكية)

A premium, production-grade bilingual (Arabic/English) GUI deployment manager built with **CustomTkinter** and **Python**. It features a modern dark/light dashboard, advanced Win32 rendering optimizations, multi-threaded background synchronization, file exclusion filtering, and post-deployment SSH command automation.

أداة احترافية لإدارة ونشر المشاريع البرمجية عبر بروتوكولات **SSH/SFTP** بواجهة رسومية ثنائية اللغة (عربية/إنجليزية) تدعم النشر المتوازي، استثناء الملفات، تشغيل الأوامر البعيدة تلقائياً، والتحسين البصري الكامل لتجنب التأخير والوميض على نظام Windows.

---

## 💾 Download Standalone Executable (تحميل البرنامج التنفيذي)

You can download the compiled standalone executable for Windows directly without needing Python installed:
* **🚀 [Download upload_project.exe](https://github.com/omom04922-spec/-Smart-SSH-SFTP-Deployer-Pro/raw/main/dist/upload_project.exe)**

يمكنك تحميل النسخة التنفيذية الجاهزة والمستقلة لنظام التشغيل Windows مباشرة دون الحاجة لتثبيت بايثون:
* **🚀 [تحميل upload_project.exe](https://github.com/omom04922-spec/-Smart-SSH-SFTP-Deployer-Pro/raw/main/dist/upload_project.exe)**

---

## ✨ Features (المميزات)

* **Bilingual UI (واجهة ثنائية اللغة)**: Full real-time switching between Arabic (RTL) and English (LTR) dynamically.
* **Modern Themes (سمات حديثة)**: Supabase-inspired premium Dark theme and high-contrast Slate/Emerald Light theme.
* **Smart Sync Queue (طابور النشر الذكي)**: Scans and highlights local modifications (NEW/MODIFY) with a pre-upload plan check.
* **Multi-threaded Background Sync (نشر متعدد الخيوط)**: Non-blocking background worker with real-time upload speed, size gauges, elapsed time, and ETA indicators.
* **File Exclusions Tag Editor (محرر استثناء الملفات)**: Clean responsive visual badges supporting glob exclusion patterns (e.g., `.git`, `node_modules`, `venv`, `__pycache__`).
* **Post-Deploy SSH Commands (أوامر ما بعد النشر)**: Create and order sequential remote terminal commands to run automatically (e.g., service restarts, dependency installations).
* **Win32 Rendering Optimizations (تحسينات العرض لـ Windows)**: Uses custom `ctypes` window class background brush updates to eliminate grey/white empty space redraw lag and flickering during window drags and resizes.

---

## 📁 Modular Architecture (بنية المشروع)

The application has been decoupled into 8 dedicated modules for maintainability and modular programming:
1. `upload_project.py` - Application coordinator and Window orchestrator.
2. `ui_panels.py` - Modular visual frame screens (`Connection`, `Exclusions`, `Commands`, `Console`, `Settings`).
3. `ui_components.py` - Reusable custom styled dialog modals and click-blocking loading screens.
4. `deploy_worker.py` - Pure background worker thread handling SFTP uploads and SSH command runs.
5. `styles.py` - Theme configuration variables and font palettes.
6. `translations.py` - Dynamic dictionary for Arabic & English UI text mappings.
7. `config.py` - Dynamic loader/saver for configuration data with executable-path persistence.
8. `helpers.py` - Utilities for time/size formatting, recursive SFTP directory building, and file exclusion tests.

---

## 🚀 Setup & Execution (التشغيل والتثبيت)

### Development Environment (بيئة التطوير)
1. Ensure Python 3.10+ is installed.
2. Install dependencies:
   ```bash
   pip install customtkinter paramiko pillow
   ```
3. Run the application:
   ```bash
   python upload_project.py
   ```

### Compile to EXE (تحويل البرنامج إلى ملف تنفيذي)
To compile a single, standalone Windows executable file:
```bash
python -m PyInstaller --clean --noconsole --onefile --icon=app_icon.ico --add-data "app_icon.ico;." --collect-all customtkinter upload_project.py
```
The output executable will be compiled in the `./dist/` directory as `upload_project.exe`.

---

## 🛠️ Configuration (ملف الإعدادات)
On launch, the app dynamically creates a local configuration file `upload_config.json` next to the script or EXE, persisting connections, SSH settings, exclusions, and commands safely across launches.

عند تشغيل البرنامج، يتم إنشاء ملف `upload_config.json` تلقائياً بجانب البرنامج لحفظ وتذكر إعدادات الاتصال، الأوامر، وقائمة الملفات المستثناة بشكل دائم.
