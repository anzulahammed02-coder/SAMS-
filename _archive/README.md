# _archive - quarantined (unused) modules

Nothing here is imported by the running application. These files were moved out of
`utils/`, `pages/` and the project root during the security audit instead of being deleted.

| Item | Why it was quarantined |
|---|---|
| `utils/auth.py`, `utils/auth_system.py` | Older auth stacks: unsalted SHA-256, default `admin123` accounts, own `users` schema. |
| `utils/database_manager.py` | Second DB layer with an incompatible `users` table and a default admin account. |
| `utils/auth_helpers.py`, `auth_middleware.py`, `auth_pages.py`, `page_protection.py` | Superseded by `utils/auth_guard.py`; some set `authenticated = True` or redirect to non-pages. |
| `utils/decorators.py` | Several unrelated files pasted into one module; could not be imported (it imported modules that do not exist) and nothing used it. Its `create_secure_page` now lives, fixed, in `templates/base_page.py`. |
| `utils/admin_stats_simulator.py`, `api_simulators.py`, `alert_system.py`, `calendar_integration.py`, `data_import.py`, `notification_center.py`, `qr_generator.py`, `theme_manager.py`, `i18n_enhanced.py`, `pwa_manager.py`, `weather_widgets.py` | Never imported by any page or module. |
| `static/custom.css`, `static/manifest.json`, `static/offline.html` | Referenced by no code (the PWA manifest pointed at icon files that do not exist). |

To restore one, move it back (e.g. `git mv _archive/utils/qr_generator.py utils/qr_generator.py`)
and review it first - several contain insecure defaults that were deliberately not carried forward.
