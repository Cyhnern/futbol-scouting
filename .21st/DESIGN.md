# Scout Ofisi — Design Context

Professional football scouting dashboard with navy (#101d38), yellow (#f4ca42), white surfaces and a cool gray canvas (#f5f6fa). Selected by the user on 2026-12-15.

Stack: Flask, Jinja2, Bootstrap 5, plain CSS and JavaScript. No frontend build step.

Shared tokens and components: `static/css/app.css`, `templates/base.html`, `templates/macros.html`. Desktop sidebar becomes a keyboard-accessible mobile drawer. Tables scroll within their own container. Honor reduced motion; keep status colors semantic. Display real database values only.

21st init completed. Hosted component search required authentication, so existing project components were reused.
