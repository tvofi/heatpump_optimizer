import json
P="tools/ci/prelude.py"; M="tools/pr/merge_main_bot.py"
s=[
(P,"sel_always_true","    return not files or any(f.startswith(SELFTEST_PREFIXES) for f in files)","    return True"),
(P,"sel_always_false","    return not files or any(f.startswith(SELFTEST_PREFIXES) for f in files)","    return False"),
(P,"sel_any_to_all","    return not files or any(f.startswith(SELFTEST_PREFIXES) for f in files)","    return not files or all(f.startswith(SELFTEST_PREFIXES) for f in files)"),
(P,"sel_empty_open","    return not files or any(f.startswith(SELFTEST_PREFIXES) for f in files)","    return any(f.startswith(SELFTEST_PREFIXES) for f in files)"),
(P,"drop_tests_prefix",'SELFTEST_PREFIXES = ("tools/", "tests/")','SELFTEST_PREFIXES = ("tools/",)'),
(P,"drop_tools_prefix",'SELFTEST_PREFIXES = ("tools/", "tests/")','SELFTEST_PREFIXES = ("tests/",)'),
(P,"prefix_no_slash",'SELFTEST_PREFIXES = ("tools/", "tests/")','SELFTEST_PREFIXES = ("tools", "tests")'),
(P,"outputs_guard_off","        else selftests(ctx) if selftests_touched(changed)\n        else \"none\"","        else selftests(ctx)"),
(P,"else_all","        else selftests(ctx) if selftests_touched(changed)\n        else \"none\"","        else selftests(ctx) if selftests_touched(changed)\n        else \"all\""),
(M,"mstate_off",'if mergeable_state is not None and str(mergeable_state).lower() != "dirty":','if False:'),
(M,"mstate_required",'if mergeable_state is not None and str(mergeable_state).lower() != "dirty":','if str(mergeable_state).lower() != "dirty":'),
(M,"unread_off",'    if ci_state is None:\n        return "skip-ci-unread"\n',''),
(M,"green_off",'    if ci_state == "green":\n        return "skip-already-green"\n',''),
(M,"active_off",'    if ci_state == "active":\n        return "skip-ci-active"\n',''),
(M,"sha_filter_off",'                if run_.get("head_sha") != head:\n                    continue\n',''),
(M,"any_completed_green",'if status == "completed" and run_.get("conclusion") == "success":','if status == "completed":'),
(M,"page_one_only",'            if len(chunk) < 100:\n                return "active" if active else "none"','            if True:\n                return "active" if active else "none"'),
(M,"heads_drop_active",'        if st in ("green", "active"):','        if st in ("green",):'),
(M,"heads_drop_green",'        if st in ("green", "active"):','        if st in ("active",):'),
(M,"heads_unread",'        if st in ("green", "active"):','        if st in ("green", "active", None):'),
(M,"wire_mstate",'                            mergeable_state=pr.get("mergeable_state"), same_repo=True,','                            same_repo=True,'),
(M,"wire_ci",'                            ci_state=lambda: head_ci_state(repo_slug, head, api=api),\n','                            ci_state=lambda: "none",\n'),
(M,"bad_chunk_none",'            if not isinstance(chunk, list):\n                return None\n',''),
(M,"except_none_state",'    except (RuntimeError, KeyError, TypeError, ValueError):\n        return None\n\n\ndef existing_ci_heads','    except (RuntimeError, KeyError, TypeError, ValueError):\n        return "none"\n\n\ndef existing_ci_heads'),
(M,"exhausted_pages",'                return "active" if active else "none"\n        return None','                return "active" if active else "none"\n        return "none"'),
(M,"cli_out_empty",'        Path(a.out).write_text("".join(f"{ln}\\n" for ln in present))','        Path(a.out).write_text("")'),
]
for f in {P,M}:
    l=[dict(name=n,file=g,old=o,new=w) for g,n,o,w in s if g==f]
    json.dump(l,open("~/rv/"+f.split('/')[-1]+".json","w"))
    t=open(f).read()
    for x in l: assert t.count(x["old"])==1,(x["name"],t.count(x["old"]))
