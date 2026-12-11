from __future__ import annotations

from pathlib import Path

from didsemver.adapters.config import GovConfig, load_profiles, save_config
from didsemver.adapters.security.signing import ensure_keys
from didsemver.application.generator.add_feature import add_feature
from didsemver.application.generator.generator_constants import TEMPLATES_DIR
from didsemver.application.generator.jinja_env import _jinja_env
from didsemver.domain.models import Category


def scaffold_governance(project_root: Path, profile: str = "generic", force: bool = False) -> list[str]:
    profiles = load_profiles()
    if profile not in profiles:
        raise ValueError(f"Unsupported profile `{profile}`. Choose from: {', '.join(sorted(profiles))}")

    gov_dir = project_root / ".agent-gov"
    gov_dir.mkdir(parents=True, exist_ok=True)
    cfg = GovConfig(profile=profile)
    save_config(project_root, cfg)
    ensure_keys(project_root)

    env = _jinja_env()
    created: list[str] = []

    k1_dir = gov_dir / Category.K1_KERNEL.dir_name
    k1_dir.mkdir(parents=True, exist_ok=True)
    for tpl_path in sorted((TEMPLATES_DIR / "kernel").glob("*.j2")):
        out = k1_dir / tpl_path.name.removesuffix(".j2")
        if force or not out.exists():
            out.write_text(
                env.get_template(f"kernel/{tpl_path.name}").render(profile=profile), encoding="utf-8",
            )
            created.append(str(out))

    k2_dir = gov_dir / Category.K2_INVARIANT.dir_name
    k2_dir.mkdir(parents=True, exist_ok=True)
    inv_files = [
        "INV_OBSERVABILITY_AND_DETERMINISM.md.j2", "INV_SECRETS_AND_SAFETY.md.j2",
        *[f"{x}.j2" for x in profiles[profile].extra_invariants],
    ]
    for tpl_name in sorted(set(inv_files)):
        if (TEMPLATES_DIR / "invariants" / tpl_name).is_file():
            out = k2_dir / tpl_name.removesuffix(".j2")
            if force or not out.exists():
                out.write_text(
                    env.get_template(f"invariants/{tpl_name}").render(profile=profile), encoding="utf-8",
                )
                created.append(str(out))

    created.extend(add_feature(project_root, "CORE", force=force))
    return created
