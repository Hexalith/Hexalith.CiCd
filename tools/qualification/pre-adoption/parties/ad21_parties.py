#!/usr/bin/env python3
"""Read-only AD-21 verifier and opt-in Pass 1 / Pass 2 provisioner for Hexalith.Parties.

Run in the maintainer's personal terminal (AD-7). Strictly distinguishes HTTP 403/5xx/
transport failures ("unverified") from confirmed absence; never prints secret values.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

REPO = "Hexalith/Hexalith.Parties"
REPO_NAME = "Hexalith.Parties"
ORG = "Hexalith"
CURSOR_APP_SLUG = "cursor"
PRESERVED_V120_TAG = "v1.2.0"
PRESERVED_V120_SHA = "cdd72b1d4a73013b04e909b5e3d82b59e61386d1"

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

SHARED_PASS1_GRANTS = (
    ("actions/secrets", "HEXALITH_REGISTRY_PULL_USERNAME", "repositories"),
    ("actions/secrets", "HEXALITH_REGISTRY_PULL_PASSWORD", "repositories"),
    ("dependabot/secrets", "HEXALITH_REGISTRY_PULL_USERNAME", "repositories"),
    ("dependabot/secrets", "HEXALITH_REGISTRY_PULL_PASSWORD", "repositories"),
    ("actions/variables", "HEXALITH_NUGET_USER", "repositories"),
)

LEGACY_PASS2_REMOVALS = (
    "AZURE_APPLICATIONID",
    "AZURE_APPLICATIONSECRET",
    "AZURE_SUBSCRIPTION_ID",
    "AZURE_TENANT_ID",
    "HEXALITH_ZOT_API_KEY",
    "HEXALITH_ZOT_USERNAME",
    "NUGET_API_KEY",
    "SONAR_TOKEN",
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
            results[name] = {"visibility": vis, "includes_parties": vis == "all"}
            continue
        rst, pages = gh_api(f"orgs/{ORG}/{kind}/{name}/repositories", paginate=True)
        if rst != 200:
            results[name] = {"visibility": vis, "includes_parties": "unverified", "http": rst}
            continue
        repos = {r.get("name") for r in flatten_pages(pages, list_key) if isinstance(r, dict)}
        results[name] = {"visibility": vis, "includes_parties": REPO_NAME in repos}
    return results


def _ensure_ruleset(existing: list[dict], *, name: str, target: str,
                    include_ref: str, rule_types: list[str]) -> dict:
    match = None
    for rs in existing:
        if rs.get("target") == target and include_ref in rs.get("include", []):
            match = rs
            break
    payload = {
        "name": match["name"] if match and match.get("name") else name,
        "target": target,
        "enforcement": "active",
        "conditions": {"ref_name": {"include": [include_ref], "exclude": []}},
        "rules": [{"type": r} for r in rule_types],
        "bypass_actors": [],
    }
    if match is None:
        st, created = gh_api(f"repos/{REPO}/rulesets", method="POST", payload=payload)
        if st == 200 and isinstance(created, dict):
            return {"status": "created", "id": created.get("id"), "name": created.get("name")}
        return {"status": "error", "http": st, "detail": created}
    if (
        match.get("enforcement") == "active"
        and sorted(match.get("rules", [])) == sorted(rule_types)
        and match.get("bypass_actors") == []
        and match.get("include") == [include_ref]
    ):
        return {"status": "already_compliant", "id": match.get("id"), "name": match.get("name")}
    st, updated = gh_api(f"repos/{REPO}/rulesets/{match['id']}", method="PUT", payload=payload)
    if st == 200 and isinstance(updated, dict):
        return {"status": "updated", "id": updated.get("id"), "name": updated.get("name")}
    return {"status": "error", "http": st, "detail": updated}


def apply_pass1(publish_enabled: str | None) -> dict:
    """Apply additive Pass 1 GitHub AD-21 preconditions (never enables immutable releases or revokes legacy)."""
    actions: dict[str, object] = {}

    st, repo = gh_api(f"repos/{REPO}")
    if st != 200 or not isinstance(repo, dict) or not repo.get("id"):
        return {"error": "cannot_read_repo", "http": st, "detail": repo}
    repo_id = int(repo["id"])
    actions["repo_id"] = repo_id

    # 1. Preserve v1.2.0 tag by creating its matching GitHub Release BEFORE adding v* tag ruleset.
    st, tag_ref = gh_api(f"repos/{REPO}/git/ref/tags/{PRESERVED_V120_TAG}")
    tag_sha = None
    if st == 200 and isinstance(tag_ref, dict):
        obj = tag_ref.get("object", {})
        if obj.get("type") == "tag" and obj.get("sha"):
            tst, tag_obj = gh_api(f"repos/{REPO}/git/tags/{obj['sha']}")
            if tst == 200 and isinstance(tag_obj, dict):
                tag_sha = tag_obj.get("object", {}).get("sha")
        else:
            tag_sha = obj.get("sha")
    if tag_sha != PRESERVED_V120_SHA:
        actions["v1_2_0_release"] = {
            "status": "error",
            "detail": f"tag {PRESERVED_V120_TAG} points to {tag_sha!r}, expected {PRESERVED_V120_SHA}",
        }
        return actions
    rst, rel = gh_api(f"repos/{REPO}/releases/tags/{PRESERVED_V120_TAG}")
    if rst == 200 and isinstance(rel, dict):
        actions["v1_2_0_release"] = {"status": "already_exists", "id": rel.get("id"), "html_url": rel.get("html_url")}
    elif rst == 404:
        cst, created_rel = gh_api(
            f"repos/{REPO}/releases",
            method="POST",
            payload={
                "tag_name": PRESERVED_V120_TAG,
                "name": PRESERVED_V120_TAG,
                "body": (
                    f"Backfilled GitHub Release for published NuGet package version 1.2.0 "
                    f"(tag `{PRESERVED_V120_TAG}` at commit `{PRESERVED_V120_SHA}`), "
                    f"created prior to enabling the `v*` tag ruleset and immutable releases (AD-21)."
                ),
                "draft": False,
                "prerelease": False,
            },
        )
        if cst == 200 and isinstance(created_rel, dict):
            actions["v1_2_0_release"] = {
                "status": "created",
                "id": created_rel.get("id"),
                "html_url": created_rel.get("html_url"),
            }
        else:
            actions["v1_2_0_release"] = {"status": "error", "http": cst, "detail": created_rel}
            return actions
    else:
        actions["v1_2_0_release"] = {"status": "error", "http": rst, "detail": rel}
        return actions

    # 2. Retention = 90 days.
    st, ret = gh_api(f"repos/{REPO}/actions/permissions/artifact-and-log-retention")
    if st == 200 and isinstance(ret, dict) and ret.get("days") == 90:
        actions["retention_days"] = {"status": "already_90"}
    else:
        pst, pres = gh_api(
            f"repos/{REPO}/actions/permissions/artifact-and-log-retention",
            method="PUT",
            payload={"days": 90},
        )
        actions["retention_days"] = {"status": "updated" if pst == 200 else "error", "http": pst, "detail": pres}

    # 3. Disable CodeQL default setup if configured.
    st, cql = gh_api(f"repos/{REPO}/code-scanning/default-setup")
    if st == 200 and isinstance(cql, dict) and cql.get("state") == "not-configured":
        actions["codeql_default_setup"] = {"status": "already_not_configured"}
    elif st == 200:
        pst, pres = gh_api(
            f"repos/{REPO}/code-scanning/default-setup",
            method="PATCH",
            payload={"state": "not-configured"},
        )
        actions["codeql_default_setup"] = {"status": "disabled" if pst == 200 else "error", "http": pst, "detail": pres}
    else:
        actions["codeql_default_setup"] = {"status": "unverified", "http": st, "detail": cql}

    # 4. Disable automated security fixes if enabled.
    st, asf = gh_api(f"repos/{REPO}/automated-security-fixes")
    if st == 200 and isinstance(asf, dict) and asf.get("enabled") is False:
        actions["automated_security_fixes"] = {"status": "already_disabled"}
    elif st == 200:
        dst, dres = gh_api(f"repos/{REPO}/automated-security-fixes", method="DELETE")
        actions["automated_security_fixes"] = {"status": "disabled" if dst == 200 else "error", "http": dst, "detail": dres}
    else:
        actions["automated_security_fixes"] = {"status": "unverified", "http": st, "detail": asf}

    # 5. Exact main and v* rulesets (bypass_actors=[]).
    existing_rulesets = _read_rulesets()
    if isinstance(existing_rulesets, list):
        actions["main_ruleset"] = _ensure_ruleset(
            existing_rulesets,
            name="Protect main",
            target="branch",
            include_ref="refs/heads/main",
            rule_types=["deletion", "non_fast_forward"],
        )
        actions["v_tags_ruleset"] = _ensure_ruleset(
            existing_rulesets,
            name="v tags",
            target="tag",
            include_ref="refs/tags/v*",
            rule_types=["deletion", "update"],
        )
    else:
        actions["rulesets"] = {"status": "error", "detail": existing_rulesets}

    # 6. Main-only hexalith-release environment.
    est, env_res = gh_api(
        f"repos/{REPO}/environments/hexalith-release",
        method="PUT",
        payload={"deployment_branch_policy": {"protected_branches": False, "custom_branch_policies": True}},
    )
    if est == 200:
        pst, policies = gh_api(f"repos/{REPO}/environments/hexalith-release/deployment-branch-policies")
        names = (
            [p.get("name") for p in policies.get("branch_policies", []) if isinstance(p, dict)]
            if pst == 200 and isinstance(policies, dict) else []
        )
        if "main" in names:
            actions["hexalith_release_environment"] = {"status": "configured", "branch_policy": "already_main"}
        else:
            bpst, bpres = gh_api(
                f"repos/{REPO}/environments/hexalith-release/deployment-branch-policies",
                method="POST",
                payload={"name": "main", "type": "branch"},
            )
            actions["hexalith_release_environment"] = {
                "status": "configured" if bpst == 200 else "error",
                "branch_policy_http": bpst,
                "branch_policy": bpres if bpst != 200 else "added_main",
            }
    else:
        actions["hexalith_release_environment"] = {"status": "error", "http": est, "detail": env_res}

    # 7. Additive org grants for shared pull secrets and NUGET user variable.
    org_grant_results: dict[str, object] = {}
    for kind, name, list_key in SHARED_PASS1_GRANTS:
        mst, meta = gh_api(f"orgs/{ORG}/{kind}/{name}")
        if mst != 200 or not isinstance(meta, dict):
            org_grant_results[f"{kind}/{name}"] = {"status": "unverified", "http": mst}
            continue
        vis = meta.get("visibility")
        if vis == "all":
            org_grant_results[f"{kind}/{name}"] = {"status": "already_all"}
            continue
        if vis != "selected":
            org_grant_results[f"{kind}/{name}"] = {"status": "unexpected_visibility", "visibility": vis}
            continue
        lst, pages = gh_api(f"orgs/{ORG}/{kind}/{name}/repositories", paginate=True)
        repos = {r.get("name") for r in flatten_pages(pages, list_key) if isinstance(r, dict)} if lst == 200 else set()
        if REPO_NAME in repos:
            org_grant_results[f"{kind}/{name}"] = {"status": "already_granted"}
            continue
        gst, gres = gh_api(f"orgs/{ORG}/{kind}/{name}/repositories/{repo_id}", method="PUT")
        org_grant_results[f"{kind}/{name}"] = {"status": "granted" if gst == 200 else "error", "http": gst, "detail": gres}
    actions["org_grants"] = org_grant_results

    # 8. Ensure HEXALITH_RELEASE_PUBLISH_ENABLED is exact "true" or "false".
    vst, vmeta = gh_api(f"repos/{REPO}/actions/variables/HEXALITH_RELEASE_PUBLISH_ENABLED")
    if vst == 200 and isinstance(vmeta, dict):
        current_val = vmeta.get("value")
        if publish_enabled is not None and current_val != publish_enabled:
            ust, ures = gh_api(
                f"repos/{REPO}/actions/variables/HEXALITH_RELEASE_PUBLISH_ENABLED",
                method="PATCH",
                payload={"name": "HEXALITH_RELEASE_PUBLISH_ENABLED", "value": publish_enabled},
            )
            actions["publish_switch"] = {"status": "updated" if ust == 200 else "error", "value": publish_enabled, "http": ust}
        elif current_val in ("true", "false"):
            actions["publish_switch"] = {"status": "preserved", "value": current_val}
        else:
            desired = publish_enabled or "true"
            ust, ures = gh_api(
                f"repos/{REPO}/actions/variables/HEXALITH_RELEASE_PUBLISH_ENABLED",
                method="PATCH",
                payload={"name": "HEXALITH_RELEASE_PUBLISH_ENABLED", "value": desired},
            )
            actions["publish_switch"] = {"status": "normalized" if ust == 200 else "error", "value": desired, "http": ust}
    elif vst == 404:
        desired = publish_enabled or "true"
        cst, cres = gh_api(
            f"repos/{REPO}/actions/variables",
            method="POST",
            payload={"name": "HEXALITH_RELEASE_PUBLISH_ENABLED", "value": desired},
        )
        actions["publish_switch"] = {"status": "created" if cst == 200 else "error", "value": desired, "http": cst}
    else:
        actions["publish_switch"] = {"status": "unverified", "http": vst, "detail": vmeta}

    actions["manual_pass1_remaining"] = [
        "Mint Parties-only Zot push identity scoped to parties, parties-mcp, parties-ui (+ /**) and add HEXALITH_REGISTRY_USERNAME / HEXALITH_REGISTRY_PASSWORD secrets to environment hexalith-release.",
        "Add additive nuget.org Trusted Publishing policy for Hexalith.Parties* naming release.yml and environment hexalith-release (keep legacy policy until Pass 2).",
        "Confirm in GitHub Org UI that cursor app (if selection=selected) excludes Hexalith.Parties.",
    ]
    return actions


def apply_pass2() -> dict:
    """Apply post-adoption Pass 2 cleanup ONLY after .github/hexalith-ci.json exists on main."""
    actions: dict[str, object] = {}

    cst, _ = gh_api(f"repos/{REPO}/contents/.github/hexalith-ci.json?ref=main")
    if cst != 200:
        return {
            "status": "refused_unadopted",
            "http": cst,
            "detail": ".github/hexalith-ci.json is not present on main; refusing Pass 2 cleanup before adoption.",
        }

    st, repo = gh_api(f"repos/{REPO}")
    if st != 200 or not isinstance(repo, dict) or not repo.get("id"):
        return {"error": "cannot_read_repo", "http": st, "detail": repo}
    repo_id = int(repo["id"])

    ist, ires = gh_api(f"repos/{REPO}/immutable-releases", method="PUT")
    actions["immutable_releases"] = {"status": "enabled" if ist == 200 else "error", "http": ist, "detail": ires}

    removals: dict[str, object] = {}
    for name in LEGACY_PASS2_REMOVALS:
        mst, meta = gh_api(f"orgs/{ORG}/actions/secrets/{name}")
        if mst == 404:
            removals[name] = {"status": "absent"}
            continue
        if mst != 200 or not isinstance(meta, dict):
            removals[name] = {"status": "unverified", "http": mst}
            continue
        if meta.get("visibility") != "selected":
            removals[name] = {"status": "non_selected_visibility", "visibility": meta.get("visibility")}
            continue
        lst, pages = gh_api(f"orgs/{ORG}/actions/secrets/{name}/repositories", paginate=True)
        repos = {r.get("name") for r in flatten_pages(pages, "repositories") if isinstance(r, dict)} if lst == 200 else set()
        if REPO_NAME not in repos:
            removals[name] = {"status": "already_excluded"}
            continue
        dst, dres = gh_api(f"orgs/{ORG}/actions/secrets/{name}/repositories/{repo_id}", method="DELETE")
        removals[name] = {"status": "removed" if dst == 200 else "error", "http": dst, "detail": dres}
    actions["legacy_secret_removals"] = removals
    actions["manual_pass2_remaining"] = [
        "Delete legacy nuget.org Trusted Publishing policies for Hexalith.Parties (retain only release.yml + hexalith-release) and confirm Hexalith.Parties* is outside legacy NUGET_API_KEY scope.",
        "Revoke legacy Zot push write permission on parties, parties-mcp, and parties-ui repositories.",
    ]
    return actions


def _read_rulesets() -> list[dict] | dict:
    st, rs_pages = gh_api(f"repos/{REPO}/rulesets?includes_parents=true", paginate=True)
    if st != 200:
        return {"unverified": st}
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
    return rulesets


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

    st, ci_cfg = gh_api(f"repos/{REPO}/contents/.github/hexalith-ci.json?ref=main")
    report["adopted_ci_config"] = "present" if st == 200 else ("absent" if st == 404 else {"unverified": st})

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

    report["rulesets"] = _read_rulesets()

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

    tst, tags_pages = gh_api(f"repos/{REPO}/tags?per_page=100", paginate=True)
    rst, rels_pages = gh_api(f"repos/{REPO}/releases?per_page=100", paginate=True)
    if tst == 200 and rst == 200:
        tags = flatten_pages(tags_pages)
        rels = flatten_pages(rels_pages)
        rel_tags = {r.get("tag_name") for r in rels if isinstance(r, dict)}
        orphans = [
            {"tag": t.get("name"), "sha": t.get("commit", {}).get("sha")}
            for t in tags
            if isinstance(t, dict) and str(t.get("name", "")).startswith("v") and t.get("name") not in rel_tags
        ]
        report["releases_and_tags"] = {
            "releases_count": len(rels),
            "drafts": [r.get("tag_name") for r in rels if isinstance(r, dict) and r.get("draft")],
            "prereleases_count": sum(1 for r in rels if isinstance(r, dict) and r.get("prerelease")),
            "orphan_v_tags": orphans,
        }
    else:
        report["releases_and_tags"] = {"unverified": {"tags_http": tst, "releases_http": rst}}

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
                    "includes_parties": (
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--apply-pass1",
        action="store_true",
        help="Provision additive Pass 1 GitHub preconditions before App adoption.",
    )
    mode.add_argument(
        "--apply-pass2",
        action="store_true",
        help="Enable immutable releases and remove legacy org secret grants AFTER App adoption.",
    )
    parser.add_argument(
        "--publish-enabled",
        choices=("true", "false"),
        default=None,
        help="Optional explicit value for HEXALITH_RELEASE_PUBLISH_ENABLED during --apply-pass1.",
    )
    args = parser.parse_args()
    output: dict[str, object] = {}
    if args.apply_pass1:
        output["pass1_actions"] = apply_pass1(args.publish_enabled)
    elif args.apply_pass2:
        output["pass2_actions"] = apply_pass2()
    output["readback"] = collect_readback()
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
