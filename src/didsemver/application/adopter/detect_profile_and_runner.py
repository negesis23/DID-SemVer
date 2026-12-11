from __future__ import annotations

from pathlib import Path

from didsemver.application.adopter.is_test_file import _is_test_file


def _detect_profile_and_runner(project_root: Path, files: list[str]) -> tuple[str, str]:
    exts = {Path(f).suffix.lower() for f in files}
    has_fe = bool(exts & {".tsx", ".jsx", ".vue", ".svelte", ".astro"})
    has_be_lang = bool(exts - {".tsx", ".jsx", ".vue", ".svelte", ".astro", ".css", ".scss", ".html"})
    pkg_json = project_root / "package.json"
    pkg_text = pkg_json.read_text(encoding="utf-8", errors="ignore").lower() if pkg_json.is_file() else ""
    pyproj = project_root / "pyproject.toml"
    py_text = pyproj.read_text(encoding="utf-8", errors="ignore").lower() if pyproj.is_file() else ""

    # Dynamic profile inference
    if has_fe and (has_be_lang or any(k in pkg_text for k in (
        "express",
        "fastify",
        "nestjs",
        "trpc",
        "prisma",
    ))):
        profile = "fullstack"
    elif has_fe or any(k in pkg_text for k in ("react", "vue", "next", "vite", "svelte", "nuxt", "astro")):
        profile = "frontend"
    elif any(k in py_text for k in ("torch", "tensorflow", "scikit-learn", "transformers", "jax")):
        profile = "ml-ai"
    elif any(k in py_text for k in (
        "fastapi",
        "flask",
        "django",
        "starlette",
        "litestar",
    )) or any(k in pkg_text for k in ("express", "fastify", "hono", "koa")):
        profile = "web-api"
    elif (
        "[project.scripts]" in py_text
        or '"bin"' in pkg_text
        or any(Path(f).parts[0].lower() == "cmd" for f in files if Path(f).parts)
    ):
        profile = "cli"
    else:
        profile = "generic"

    # Dynamic multi-ecosystem test runner inference
    if (project_root / "pytest.ini").is_file() or "pytest" in py_text:
        verify_cmd = "pytest -q"
    elif any(_is_test_file(f) and f.endswith(".py") for f in files):
        verify_cmd = "python3 -m unittest discover -s tests -q"
    elif (project_root / "bun.lockb").is_file() or (project_root / "bun.lock").is_file():
        verify_cmd = "bun test"
    elif (project_root / "deno.json").is_file() or (project_root / "deno.jsonc").is_file():
        verify_cmd = "deno test"
    elif pkg_json.is_file() and '"test"' in pkg_text:
        if (project_root / "pnpm-lock.yaml").is_file():
            verify_cmd = "pnpm test"
        elif (project_root / "yarn.lock").is_file():
            verify_cmd = "yarn test"
        else:
            verify_cmd = "npm test"
    elif (project_root / "Cargo.toml").is_file():
        verify_cmd = "cargo test"
    elif (project_root / "go.mod").is_file():
        verify_cmd = "go test ./..."
    elif (project_root / "build.zig").is_file():
        verify_cmd = "zig build test"
    elif (project_root / "mix.exs").is_file():
        verify_cmd = "mix test"
    elif (project_root / "pubspec.yaml").is_file():
        verify_cmd = "dart test"
    elif (project_root / "Package.swift").is_file():
        verify_cmd = "swift test"
    elif (project_root / "Gemfile").is_file():
        verify_cmd = "bundle exec rspec"
    elif (project_root / "composer.json").is_file():
        verify_cmd = "phpunit"
    elif (project_root / "pom.xml").is_file():
        verify_cmd = "mvn test"
    elif (project_root / "gradlew").is_file():
        verify_cmd = "./gradlew test"
    elif (project_root / "build.gradle").is_file() or (project_root / "build.gradle.kts").is_file():
        verify_cmd = "gradle test"
    elif any(project_root.glob("*.sln")) or any(project_root.glob("*.csproj")):
        verify_cmd = "dotnet test"
    elif (project_root / "Justfile").is_file() or (project_root / "justfile").is_file():
        verify_cmd = "just test"
    elif (project_root / "Makefile").is_file():
        mk = (project_root / "Makefile").read_text(encoding="utf-8", errors="ignore")
        verify_cmd = "make test" if "\ntest:" in mk or mk.startswith("test:") else ""
    else:
        verify_cmd = ""

    return profile, verify_cmd
