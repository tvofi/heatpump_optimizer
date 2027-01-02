Fix done: 0b422d248b0ecd974b181d3047b406cca68de8d3

R13-ASSISTANT-REMOVAL. Branch handoff-wip/r13-assistant-removal. BODY.md and TITLE.txt beside this file.

Findings: #5105, #5205, #5224, #5265, #5324, #5647 settled by removal (test: the update section of
tests/features_surface.py; finders' harnesses in BODY.md; those for #5205, #5224, #5265 were not found on any ref).

Not run or not met:
- no full gate run completed at the head (see BODY.md, Red checks);
- the design's help sentences for structure, era, foundation, heated area and upper emitter are not on main and are
  not added here (help texts, not set-up checks);
- the seven carries R13-ASSISTANT-REMOVAL#0..6 are known by title only and none was reproduced separately;
- closures were pruned, not re-derived;
- of the rendered views, only the card's setup figures (light, dark, desktop) and the finish-menu picture were drawn
  and looked at.
