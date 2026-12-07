#!/usr/bin/env python3
"""Read-only AD-21 verifier (with explicit opt-in main ruleset bypass fix) for Hexalith.Memories.

Run in the maintainer's personal terminal. Strictly distinguishes HTTP 403/5xx/transport
failures ("unverified") from confirmed absence; never prints secret or token values.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

REPO = "Hexalith/Hexalith.Memories"
REPO_NAME = "Hexalith.Memories"
ORG = "Hexalith"
CURSOR_APP_SLUG = "cursor"
MAIN_RULESET_ID = 15760772

ORG_ACTIONS_SECRETS = (
    "AZURE_APPLICATIONID",
    "AZURE_APPLICATIONSECRET",
    "AZURE_SUBSCRIPTION_ID",
    "AZURE_TENANT_ID",
    "HEXALITH_REGISTRY_PULL_PASSWORD",
    "HEXALITH_REGISTRY_PULL_USERNAME",
    "HEXALITH_ZOT_API_KEY",
    "HEXALITH_ZOT_USERNAME",
    "NUGET_API_KEY",
    "SONAR_TOKEN",
)
ORG_DEPENDABOT_SECRETS = (
    "HEXALITH_REGISTRY_PULL_PASSWORD",
    "HEXALITH_REGISTRY_PULL_USERNAME",
)
ORG_ACTIONS_VARIABLES = (
    "AZURE_REGISTRY",
    "HEXALITH_NUGET_USER",
    "HEXALITH_ZOT_REGISTRY",
)


def _parse_json_stream(text: str) -> list:
    """Parse one or more concatenated JSON documents emitted by `gh api --paginate`."""
    decoder = json.JSONDecoder()
    idx = 0
    length = len(text)
    pages: list = []
    while idx < length:
        while idx < length and text[idx].isspace():
            idx += 1
        if idx >= length:
            break
        obj, idx = decoder.raw_decode(text, idx)
        pages.append(obj)
    return pages


def gh_api(path: str, *, method: str = "GET", paginate: bool = False,
           payload: dict | None = None) -> tuple[int, object]:
    """Call gh api without swallowing errors; return (http_status_or_0, parsed_json_or_error)."""
    cmd = ["gh", "api", "--method", method]
    if paginate:
        cmd.append("--paginate")
    cmd.append(path)
    stdin_text = None
    if payload is not None:
        cmd.extend(["--input", "-"])
        stdin_text = json.dumps(payload)
    proc = subprocess.run(cmd, input=stdin_text, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout).strip()
        match = re.search(r"HTTP (\d{3})", err)
        code = int(match.group(1)) if match else 0
        return code, err.splitlines()[0] if err else f"gh exit {proc.returncode}"
    text = proc.stdout.strip()
    if not text:
        return 200, [] if paginate else None
    try:
        return 200, _parse_json_stream(text) if paginate else json.loads(text)
    except json.JSONDecodeError as exc:
        return 0, f"invalid JSON: {exc}"


def flatten_pages(data: object, key: str | None = None) -> list:
    if not isinstance(data, list):
        return []
    out: list = []
    for page in data:
        if key is None:
            if isinstance(page, list):
                out.extend(page)
            elif page is not None:
                out.append(page)
        elif isinstance(page, dict) and isinstance(page.get(key), list):
            out.extend(page[key])
    return out


def fix_main_bypass() -> dict:
    status, current = gh_api(f"repos/{REPO}/rulesets/{MAIN_RULESET_ID}")
    if status != 200 or not isinstance(current, dict):
        return {"status": "error", "http": status, "detail": current}
    before = current.get("bypass_actors", [])
    if not before:
        return {"status": "already_empty", "id": MAIN_RULESET_ID, "bypass_actors": []}
    payload = {
        "name": current["name"],
        "target": current["target"],
        "enforcement": current["enforcement"],
        "conditions": current["conditions"],
        "rules": current["rules"],
        "bypass_actors": [],
    }
    put_status, updated = gh_api(f"repos/{REPO}/rulesets/{MAIN_RULESET_ID}", method="PUT", payload=payload)
    if put_status != 200 or not isinstance(updated, dict):
        return {"status": "error", "http": put_status, "detail": updated}
    return {
        "status": "updated",
        "id": updated.get("id"),
        "before_count": len(before),
        "bypass_actors": updated.get("bypass_actors", []),
    }


def check_org_selected_membership(kind: str, names: tuple[str, ...], list_key: str) -> dict[str, object]:
    results: dict[str, object] = {}
    for name in names:
        st, meta = gh_api(f"orgs/{ORG}/{kind}/{name}")
        if st == 404:
            results[name] = {"state": "absent"}
            continue
        if st != 200 or not isinstance(meta, dict):
            results[name] = {"state": "unverified", "http": st}
            continue
        vis = meta.get("visibility")
        if vis != "selected":
            results[name] = {"visibility": vis, "includes_memories": vis == "all"}
            continue
        rst, pages = gh_api(f"orgs/{ORG}/{kind}/{name}/repositories", paginate=True)
        if rst != 200:
            results[name] = {"visibility": vis, "includes_memories": "unverified", "http": rst}
            continue
        repos = {r.get("name") for r in flatten_pages(pages, list_key) if isinstance(r, dict)}
        results[name] = {"visibility": vis, "includes_memories": REPO_NAME in repos}
    return results


def collect_readback() -> dict:
    report: dict[str, object] = {"repository": REPO}

    st, user = gh_api("user")
    report["account"] = user.get("login") if st == 200 and isinstance(user, dict) else {"unverified": st}

    st, repo = gh_api(f"repos/{REPO}")
    if st == 200 and isinstance(repo, dict):
        report["repo"] = {
            "id": repo.get("id"),
            "default_branch": repo.get("default_branch"),
            "private": repo.get("private"),
        }
    else:
        report["repo"] = {"unverified": st}

    st, ret = gh_api(f"repos/{REPO}/actions/permissions/artifact-and-log-retention")
    report["retention_days"] = ret.get("days") if st == 200 and isinstance(ret, dict) else {"unverified": st}

    st, imm = gh_api(f"repos/{REPO}/immutable-releases")
    report["immutable_releases"] = imm.get("enabled") if st == 200 and isinstance(imm, dict) else {"unverified": st}

    st, cql_def = gh_api(f"repos/{REPO}/code-scanning/default-setup")
    report["codeql_default_setup"] = cql_def.get("state") if st == 200 and isinstance(cql_def, dict) else {"unverified": st}

    st, asf = gh_api(f"repos/{REPO}/automated-security-fixes")
    report["automated_security_fixes"] = asf.get("enabled") if st == 200 and isinstance(asf, dict) else {"unverified": st}

    st, bp = gh_api(f"repos/{REPO}/branches/main/protection")
    if st == 404:
        report["classic_main_protection"] = "absent"
    elif st == 200:
        report["classic_main_protection"] = "present"
    else:
        report["classic_main_protection"] = {"unverified": st}

    st, rs_pages = gh_api(f"repos/{REPO}/rulesets?includes_parents=true", paginate=True)
    if st == 200:
        rulesets = []
        for summary in flatten_pages(rs_pages):
            if not isinstance(summary, dict) or not summary.get("id"):
                continue
            dst, detail = gh_api(f"repos/{REPO}/rulesets/{summary['id']}")
            if dst == 200 and isinstance(detail, dict):
                rulesets.append({
                    "id": detail.get("id"),
                    "name": detail.get("name"),
                    "target": detail.get("target"),
                    "enforcement": detail.get("enforcement"),
                    "include": detail.get("conditions", {}).get("ref_name", {}).get("include", []),
                    "rules": [r.get("type") for r in detail.get("rules", []) if isinstance(r, dict)],
                    "bypass_actors": detail.get("bypass_actors", []),
                })
            else:
                rulesets.append({"id": summary.get("id"), "unverified": dst})
        report["rulesets"] = rulesets
    else:
        report["rulesets"] = {"unverified": st}

    st, env_hr = gh_api(f"repos/{REPO}/environments/hexalith-release")
    if st == 200 and isinstance(env_hr, dict):
        pst, policies = gh_api(f"repos/{REPO}/environments/hexalith-release/deployment-branch-policies")
        sst, secrets_meta = gh_api(f"repos/{REPO}/environments/hexalith-release/secrets")
        report["hexalith_release_environment"] = {
            "deployment_branch_policy": env_hr.get("deployment_branch_policy"),
            "branch_policies": (
                [{"name": p.get("name"), "type": p.get("type")} for p in policies.get("branch_policies", [])]
                if pst == 200 and isinstance(policies, dict) else {"unverified": pst}
            ),
            "secret_names": (
                sorted(s.get("name", "") for s in secrets_meta.get("secrets", []))
                if sst == 200 and isinstance(secrets_meta, dict) else {"unverified": sst}
            ),
        }
    elif st == 404:
        report["hexalith_release_environment"] = "absent"
    else:
        report["hexalith_release_environment"] = {"unverified": st}

    st, vars_meta = gh_api(f"repos/{REPO}/actions/variables")
    if st == 200 and isinstance(vars_meta, dict):
        report["repo_variables"] = {
            v.get("name"): v.get("value") for v in vars_meta.get("variables", []) if isinstance(v, dict)
        }
    else:
        report["repo_variables"] = {"unverified": st}

    st, analyses_pages = gh_api(f"repos/{REPO}/code-scanning/analyses?per_page=100", paginate=True)
    if st == 200:
        analyses = flatten_pages(analyses_pages)
        distinct = sorted({
            (a.get("analysis_key", ""), a.get("category", ""), a.get("ref", ""))
            for a in analyses if isinstance(a, dict)
        })
        report["codeql_analyses"] = {
            "total": len(analyses),
            "distinct": [{"analysis_key": k, "category": c, "ref": r} for k, c, r in distinct],
        }
    else:
        report["codeql_analyses"] = {"unverified": st}

    st, alerts_pages = gh_api(f"repos/{REPO}/code-scanning/alerts?state=open&per_page=100", paginate=True)
    if st == 200:
        alerts = flatten_pages(alerts_pages)
        open_hc = sorted(
            a["number"] for a in alerts
            if isinstance(a, dict) and a.get("rule", {}).get("security_severity_level") in ("high", "critical")
        )
        report["open_high_critical_codeql_alerts"] = open_hc
    else:
        report["open_high_critical_codeql_alerts"] = {"unverified": st}

    st, inst_pages = gh_api(f"orgs/{ORG}/installations", paginate=True)
    if st == 200:
        apps = flatten_pages(inst_pages, "installations")
        cursor = next((a for a in apps if isinstance(a, dict) and a.get("app_slug") == CURSOR_APP_SLUG), None)
        cicd_app = next((a for a in apps if isinstance(a, dict) and a.get("app_slug") == "hexalith-cicd"), None)
        report["org_apps"] = {
            "hexalith_cicd": (
                {"id": cicd_app.get("id"), "repository_selection": cicd_app.get("repository_selection")}
                if cicd_app else "absent"
            ),
            "cursor": (
                {
                    "id": cursor.get("id"),
                    "repository_selection": cursor.get("repository_selection"),
                    "includes_memories": (
                        "unverified_requires_org_ui"
                        if cursor.get("repository_selection") == "selected"
                        else cursor.get("repository_selection") == "all"
                    ),
                }
                if cursor else "absent"
            ),
        }
    else:
        report["org_apps"] = {"unverified": st}

    report["org_actions_secrets"] = check_org_selected_membership("actions/secrets", ORG_ACTIONS_SECRETS, "repositories")
    report["org_dependabot_secrets"] = check_org_selected_membership("dependabot/secrets", ORG_DEPENDABOT_SECRETS, "repositories")
    report["org_actions_variables"] = check_org_selected_membership("actions/variables", ORG_ACTIONS_VARIABLES, "repositories")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fix-main-bypass",
        action="store_true",
        help=f"Set bypass_actors=[] on {REPO} main ruleset {MAIN_RULESET_ID} before readback.",
    )
    args = parser.parse_args()
    output: dict[str, object] = {}
    if args.fix_main_bypass:
        output["main_bypass_reconciliation"] = fix_main_bypass()
    output["readback"] = collect_readback()
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
