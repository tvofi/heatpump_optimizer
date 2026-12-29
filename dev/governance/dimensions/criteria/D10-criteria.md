# D10 acceptance criteria: platinum, rule by rule

The owner's brief is quoted in `D10.md` (asking for `platinum`).
`manifest.json` declares `platinum`; the register is `quality_scale.yaml` in
the integration.

Drafted under mandate 6893738184 (scope all); binding until rewritten.

- **Q1 the register.** Every rule of bronze, silver, gold and platinum on
  Home Assistant's current checklist (`D10.md` step 1) has a row, and every
  row reads `done` or `exempt`; every `exempt` row carries a `comment`
  stating why the rule cannot apply. Command, printing each row that fails:

      python3 -c "import yaml,sys;r=yaml.safe_load(open(sys.argv[1]))['rules'];\
      [print(k,v) for k,v in r.items() if (v if isinstance(v,str) else v['status']) not in ('done','exempt')\
      or (not isinstance(v,str) and v['status']=='exempt' and not str(v.get('comment','')).strip())\
      or (v=='exempt')]" custom_components/heatpump_optimizer/quality_scale.yaml

  Pass: no line, and no checklist rule missing a row. Fail: either. A row reading `todo` (or `manifest.json` below `platinum`) is a product/dependency defect (`stop_rule_class: bug`) owed a fix to reach `done` or a true `exempt`, never hygiene satisfied by documenting why the row is `todo`.
- **Q2 every site.** Every `done` row holds at every site the rule reaches
  (`D10.md` step 1). One violation makes `done` false.
- **Q3 exemptions stay true.** Every `exempt` row's reason stays true of the
  code; a contradicted reason fails.
