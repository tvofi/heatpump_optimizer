Bumps the pip group in /tests with 16 updates:

| Package | From | To |
| --- | --- | --- |
| [cython](https://github.com/cython/cython) | `3.3.1` | `3.3.2` |
| [packaging](https://github.com/pypa/packaging) | `26.3` | `26.4` |
| [pyyaml](https://github.com/yaml/pyyaml) | `6.0.3` | `6.0.4` |
| [coverage](https://github.com/coveragepy/coveragepy) | `7.17.3` | `7.17.5` |
| [py-spy](https://github.com/benfred/py-spy) | `0.4.3` | `0.4.4` |
| [boto3](https://github.com/boto/boto3) | `1.44.6` | `1.44.12` |
| [botocore](https://github.com/boto/botocore) | `1.44.6` | `1.44.12` |
| [certifi](https://github.com/certifi/python-certifi) | `2026.10.23` | `2026.11.20` |
| [charset-normalizer](https://github.com/jawah/charset_normalizer) | `3.5.2` | `3.5.3` |
| [cronsim](https://github.com/cuu508/cronsim) | `2.8` | `2.9` |
| [grpcio](https://github.com/grpc/grpc) | `1.85.3` | `1.85.4` |
| [hass-nabucasa](https://github.com/NabuCasa/hass-nabucasa) | `2.8.1` | `2.9.0` |
| [homeassistant](https://github.com/home-assistant/core) | `2026.11.2` | `2026.11.3` |
| [librt](https://github.com/mypyc/librt) | `0.16.0` | `0.17.0` |
| [regex](https://github.com/mrabarnett/mrab-regex) | `2026.11.19` | `2026.11.25` |
| [uv](https://github.com/astral-sh/uv) | `0.13.9` | `0.13.10` |

Updates `cython` from 3.3.1 to 3.3.2
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/cython/cython/blob/master/CHANGES.rst">cython's changelog</a>.</em></p>
<blockquote>
<h1>3.3.2 (2026-11-25)</h1>
<h2>Bugs fixed</h2>
<ul>
<li>
<p>Since Cython 3.3.0, parallel code following a <code>prange()</code> for-loop could start executing
before all loop iterations had finished.
Patch by Arthur Lacote.  (Github issue :issue:<code>8120</code>)</p>
</li>
<li>
<p>A race condition in the auto-pickle code was fixed for freethreading builds.
(Github issue :issue:<code>8107</code>)</p>
</li>
<li>
<p><code>None</code> default values passed into optimised string methods (as start/end position)
were mishandled and let the call fail.
(Github issue :issue:<code>8098</code>)</p>
</li>
<li>
<p>Decoding bytes literals in place crashed Cython.
Patch by 0z5a.  (Github issue :issue:<code>8134</code>)</p>
</li>
<li>
<p><code>cython.collection_type()</code> did not work in PyPy.
(Github issue :issue:<code>8133</code>)</p>
</li>
<li>
<p>Warnings about &quot;implicit <code>__init__.py</code> creation&quot; in Bazel builds were resolved.
Patch by David Sanderson.  (Github issue :issue:<code>8132</code>)</p>
</li>
<li>
<p><code>Errors.close_listing_file()</code> failed to clear the echo file reference,
allowing later writes to closed files.
Patch by Lumír Balhar.  (Github issue :issue:<code>8128</code>)</p>
</li>
</ul>
<h2>Other changes</h2>
<ul>
<li>
<p>Limited API builds now explicitly use the <code>Py_IncRef()</code> / <code>Py_DecRef()</code> functions
instead of the respective macros to make it safer to use modules built for old Limited API
versions in CPython 3.14 and later.
(Github issue :issue:<code>8125</code>)</p>
</li>
<li>
<p>Cythonizing under GraalPython now avoids parallel jobs by default to limit the memory usage.
Patch by Michael Šimáček.  (Github issue :issue:<code>8143</code>)</p>
</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/cython/cython/commit/af49ae1018f9389d5b8d7ab2f1554edc8005b10b"><code>af49ae1</code></a> Update changelog.</li>
<li><a href="https://github.com/cython/cython/commit/9fcf3b4dbe2c78dca421180f8e1d4673d75b0e27"><code>9fcf3b4</code></a> Fix registering sequence/mapping on PyPy static types (<a href="https://redirect.github.com/cython/cython/issues/8133">GH-8133</a>)</li>
<li><a href="https://github.com/cython/cython/commit/e9d7f4af370f3f9e3a430c3796e7e3744f9884a3"><code>e9d7f4a</code></a> Prepare release of 3.3.2.</li>
<li><a href="https://github.com/cython/cython/commit/4ffb9c483a5abf872ed97c0c558e21a981947e83"><code>4ffb9c4</code></a> Update changelog.</li>
<li><a href="https://github.com/cython/cython/commit/da36d13b22f1c68696e5ea15ad15984b3718197d"><code>da36d13</code></a> CI: make success gates fail on cancelled jobs and detector failures (<a href="https://redirect.github.com/cython/cython/issues/8112">#8112</a>)</li>
<li><a href="https://github.com/cython/cython/commit/722413af8196ccb063e837c29f2d4d031b7accb9"><code>722413a</code></a> Fix a few issues with the TSAN workflow run (<a href="https://redirect.github.com/cython/cython/issues/8111">#8111</a>)</li>
<li><a href="https://github.com/cython/cython/commit/93e6ae11c974b23e70e849f616d4ba79a0e6ddd2"><code>93e6ae1</code></a> Reset echo_file in close_listing_file() to avoid writing to a closed stderr (...</li>
<li><a href="https://github.com/cython/cython/commit/c70959c89ab3171f455ed4f45a7b1e0936588352"><code>c70959c</code></a> fix implicit <strong>init</strong>.py creation warnings (<a href="https://redirect.github.com/cython/cython/issues/8132">#8132</a>)</li>
<li><a href="https://github.com/cython/cython/commit/5dd1581328b602ca3def42816037977a2eec0969"><code>5dd1581</code></a> Keep the end barrier of prange when code follows it in a parallel block (<a href="https://redirect.github.com/cython/cython/issues/8121">#8121</a>)</li>
<li><a href="https://github.com/cython/cython/commit/3ce8ed2945bfa5de9dd530c80483a47327979a66"><code>3ce8ed2</code></a> Default to 1 worker process on GraalPy in cythonize (<a href="https://redirect.github.com/cython/cython/issues/8143">#8143</a>)</li>
<li>Additional commits viewable in <a href="https://github.com/cython/cython/compare/3.3.1...3.3.2">compare view</a></li>
</ul>
</details>
<br />

Updates `packaging` from 26.3 to 26.4
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/pypa/packaging/releases">packaging's releases</a>.</em></p>
<blockquote>
<h2>26.4</h2>
<!-- raw HTML omitted -->
<h2>What's Changed</h2>
<h3>Removals</h3>
<ul>
<li>Drop support for EOL Python 3.9. (<a href="https://redirect.github.com/pypa/packaging/pull/1354">#1354</a>)</li>
</ul>
<h3>Features</h3>
<ul>
<li>Add <code>prepare_environment()</code> and <code>Marker.evaluate_prepared()</code> to evaluate many markers against one prepared environment. <code>Pylock.select()</code> now uses them. (<a href="https://redirect.github.com/pypa/packaging/pull/1469">#1469</a>)</li>
<li>Add <code>__replace__</code> to <code>Requirement</code>, <code>Specifier</code>, and <code>SpecifierSet</code>, for <code>copy.replace()</code> on Python 3.13+. (<a href="https://redirect.github.com/pypa/packaging/pull/1377">#1377</a>, <a href="https://redirect.github.com/pypa/packaging/pull/1457">#1457</a>)</li>
<li>Add <code>VersionRange.from_bounds()</code> to make a range from explicit bounds. (<a href="https://redirect.github.com/pypa/packaging/pull/1475">#1475</a>)</li>
<li>Add <code>VersionRange.snap_bounds()</code> to move range endpoints onto known versions. (<a href="https://redirect.github.com/pypa/packaging/pull/1477">#1477</a>)</li>
<li>Add <code>VersionRange.relation()</code> and <code>RangeRelation</code>, which give containment and disjointness in one pass. (<a href="https://redirect.github.com/pypa/packaging/pull/1473">#1473</a>)</li>
<li>Add <code>interpreter_abi()</code>. (<a href="https://redirect.github.com/pypa/packaging/pull/611">#611</a>)</li>
<li><code>Marker.evaluate()</code> accepts a set of names for <code>extra</code>, to evaluate a marker against several selected extras at once. (<a href="https://redirect.github.com/pypa/packaging/pull/1438">#1438</a>)</li>
<li>Add <code>message</code>, <code>source</code>, and <code>span</code> attributes to <code>InvalidRequirement</code> and <code>InvalidMarker</code> for syntax errors. (<a href="https://redirect.github.com/pypa/packaging/pull/1547">#1547</a>, <a href="https://redirect.github.com/pypa/packaging/pull/1554">#1554</a>)</li>
</ul>
<h3>Behavior adaptations</h3>
<ul>
<li><code>str()</code> of markers joined with <code>&amp;</code> or <code>|</code> has fewer parentheses when unambiguous. Evaluation and parsed markers do not change. (<a href="https://redirect.github.com/pypa/packaging/pull/1510">#1510</a>)</li>
<li>The <code>pylock</code> and <code>direct_url</code> dataclasses use <code>__slots__</code>. Pickles from 26.3 still load. (<a href="https://redirect.github.com/pypa/packaging/pull/1366">#1366</a>, <a href="https://redirect.github.com/pypa/packaging/pull/1548">#1548</a>)</li>
<li><code>Version.__replace__()</code> raises <code>TypeError</code> for unknown keyword arguments instead of ignoring them. (<a href="https://redirect.github.com/pypa/packaging/pull/1378">#1378</a>)</li>
</ul>
<h3>Fixes for versions and specifiers</h3>
<ul>
<li>Parse plain strings in the iterable form of <code>SpecifierSet</code>, and raise <code>TypeError</code> for elements that are not <code>Specifier</code> or <code>str</code>. (<a href="https://redirect.github.com/pypa/packaging/pull/1485">#1485</a>)</li>
<li>Reject an empty arbitrary-equality version (<code>===</code>) in specifiers and requirements. (<a href="https://redirect.github.com/pypa/packaging/pull/1430">#1430</a>)</li>
<li>Reject non-ASCII letters in <code>~=</code> pre, post, and dev segments. (<a href="https://redirect.github.com/pypa/packaging/pull/1384">#1384</a>)</li>
<li>Keep the explicit pre-release opt-in of a literal pre-release version that overlaps an ordinary bound in a <code>VersionRange</code>. (<a href="https://redirect.github.com/pypa/packaging/pull/1511">#1511</a>)</li>
<li>Support <code>copy</code> and <code>pickle</code> for <code>VersionRange</code>, which raised <code>TypeError</code> before. (<a href="https://redirect.github.com/pypa/packaging/pull/1504">#1504</a>)</li>
</ul>
<h3>Fixes for requirements and markers</h3>
<ul>
<li>Reject all whitespace in the URL of a requirement, including Unicode whitespace such as a no-break space. (<a href="https://redirect.github.com/pypa/packaging/pull/1379">#1379</a>)</li>
<li>Parse <code>===</code> followed by a comma and a spaced specifier in a requirement. (<a href="https://redirect.github.com/pypa/packaging/pull/1531">#1531</a>)</li>
<li>Keep the <code>prereleases</code> override of each specifier when a <code>Requirement</code> is pickled or copied. (<a href="https://redirect.github.com/pypa/packaging/pull/1462">#1462</a>)</li>
<li>Raise <code>InvalidMarker</code> for markers nested more than 200 levels deep. (<a href="https://redirect.github.com/pypa/packaging/pull/1450">#1450</a>)</li>
<li>Keep chains of <code>&amp;</code> and <code>|</code> on markers flat, so long chains do not raise. (<a href="https://redirect.github.com/pypa/packaging/pull/1510">#1510</a>)</li>
<li><code>Marker.evaluate()</code> raises <code>UndefinedComparison</code> when <code>extras</code> or <code>dependency_groups</code> is a string instead of a set. (<a href="https://redirect.github.com/pypa/packaging/pull/1507">#1507</a>)</li>
</ul>
<h3>Fixes for metadata and licenses</h3>
<ul>
<li>Validate and serialize inherited fields in <code>Metadata</code> subclasses. (<a href="https://redirect.github.com/pypa/packaging/pull/1454">#1454</a>)</li>
<li>Reject Windows drive-relative <code>License-File</code> paths like <code>C:LICENSE</code>. (<a href="https://redirect.github.com/pypa/packaging/pull/1382">#1382</a>)</li>
<li>Use one spelling, the first one, for case variants of a <code>LicenseRef-</code> identifier in <code>canonicalize_license_expression()</code>. (<a href="https://redirect.github.com/pypa/packaging/pull/1412">#1412</a>)</li>
<li>Reject non-ASCII <code>LicenseRef-</code> identifiers before normalization. (<a href="https://redirect.github.com/pypa/packaging/pull/1481">#1481</a>)</li>
</ul>
<!-- raw HTML omitted -->
</blockquote>
<p>... (truncated)</p>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/pypa/packaging/blob/main/CHANGELOG.rst">packaging's changelog</a>.</em></p>
<blockquote>
<p>26.4 - 2026-11-23</p>
<pre><code>
Removals:
<ul>
<li>Drop support for EOL Python 3.9. (:pull:<code>1354</code>)</li>
</ul>
<p>Features:</p>
<ul>
<li>Add :func:<code>~packaging.markers.prepare_environment</code> and<br />
:meth:<code>Marker.evaluate_prepared() &amp;lt;packaging.markers.Marker.evaluate_prepared&amp;gt;</code><br />
to evaluate many markers against one prepared environment.<br />
<code>Pylock.select()</code> now uses them. (:pull:<code>1469</code>)</li>
<li>Add <code>__replace__</code> to :class:<code>~packaging.requirements.Requirement</code>,<br />
:class:<code>~packaging.specifiers.Specifier</code>, and<br />
:class:<code>~packaging.specifiers.SpecifierSet</code>, for <code>copy.replace()</code> on<br />
Python 3.13+. (:pull:<code>1377</code>, :pull:<code>1457</code>)</li>
<li>Add :meth:<code>VersionRange.from_bounds() &amp;lt;packaging.ranges.VersionRange.from_bounds&amp;gt;</code><br />
to make a range from explicit bounds. (:pull:<code>1475</code>)</li>
<li>Add :meth:<code>VersionRange.snap_bounds() &amp;lt;packaging.ranges.VersionRange.snap_bounds&amp;gt;</code><br />
to move range endpoints onto known versions. (:pull:<code>1477</code>)</li>
<li>Add :meth:<code>VersionRange.relation() &amp;lt;packaging.ranges.VersionRange.relation&amp;gt;</code><br />
and :class:<code>~packaging.ranges.RangeRelation</code>, which give containment and<br />
disjointness in one pass. (:pull:<code>1473</code>)</li>
<li>Add :func:<code>~packaging.tags.interpreter_abi</code>. (:pull:<code>611</code>)</li>
<li><code>Marker.evaluate()</code> accepts a set of names for <code>extra</code>, to evaluate<br />
a marker against several selected extras at once. (:pull:<code>1438</code>)</li>
<li>Add <code>message</code>, <code>source</code>, and <code>span</code> attributes to<br />
:class:<code>~packaging.requirements.InvalidRequirement</code> and<br />
:class:<code>~packaging.markers.InvalidMarker</code> for syntax errors. (:pull:<code>1547</code>, :pull:<code>1554</code>)</li>
</ul>
<p>Behavior adaptations:</p>
<ul>
<li><code>str()</code> of markers joined with <code>&amp;amp;</code> or <code>|</code> has fewer parentheses when<br />
unambiguous. Evaluation and parsed markers do not change. (:pull:<code>1510</code>)</li>
<li>The <code>pylock</code> and <code>direct_url</code> dataclasses use <code>__slots__</code>.  Pickles<br />
from 26.3 still load. (:pull:<code>1366</code>, :pull:<code>1548</code>)</li>
<li><code>Version.__replace__()</code> raises <code>TypeError</code> for unknown keyword arguments<br />
instead of ignoring them. (:pull:<code>1378</code>)</li>
</ul>
<p>Fixes for versions and specifiers:</p>
<ul>
<li>Parse plain strings in the iterable form of <code>SpecifierSet</code>, and raise<br />
<code>TypeError</code> for elements that are not <code>Specifier</code> or <code>str</code>.<br />
(:pull:<code>1485</code>)</li>
<li>Reject an empty arbitrary-equality version (<code>===</code>) in specifiers and<br />
requirements. (:pull:<code>1430</code>)</li>
<li>Reject non-ASCII letters in <code>~=</code> pre, post, and dev segments.<br />
(:pull:<code>1384</code>)</li>
<li>Keep the explicit pre-release opt-in of a literal pre-release version that<br />
&lt;/tr&gt;&lt;/table&gt;<br />
</code></pre></li>
</ul>
</blockquote>
<p>... (truncated)</p>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/pypa/packaging/commit/19a13d0652ab358ac6be3f069a7fb2f1b304ac73"><code>19a13d0</code></a> Bump for release</li>
<li><a href="https://github.com/pypa/packaging/commit/20de131f397a24a2d1723ff90c17f2e5b33d2766"><code>20de131</code></a> docs(changelog): notes for 26.4 (<a href="https://redirect.github.com/pypa/packaging/issues/1535">#1535</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/56402fd893884645375adffedd54a765779f4040"><code>56402fd</code></a> perf(specifiers): avoid canonicalize_version in Specifier (<a href="https://redirect.github.com/pypa/packaging/issues/1571">#1571</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/641a31f7efd76256de24c35a7dd4be53048acfb1"><code>641a31f</code></a> chore(bench): rename pubgrub benchmark to resolver: pubgrub (<a href="https://redirect.github.com/pypa/packaging/issues/1570">#1570</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/efc0071b27d206d1b41f5a490ddaa60ea1c4001f"><code>efc0071</code></a> perf(ranges): use binary search for version filtering and membership checks (...</li>
<li><a href="https://github.com/pypa/packaging/commit/a6308d48ab469499d9cb617501876132255dc7be"><code>a6308d4</code></a> perf(ranges): store the plain flag on VersionRange (<a href="https://redirect.github.com/pypa/packaging/issues/1564">#1564</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/126bc239ab46477f18f2344f03300a0aa20867c1"><code>126bc23</code></a> ci(downstream): use PDM's locked argcomplete version (<a href="https://redirect.github.com/pypa/packaging/issues/1566">#1566</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/3be01d3d5bb6fa5a9f6d7bd391e09ff2f3c4f95a"><code>3be01d3</code></a> docs: fix typos (<a href="https://redirect.github.com/pypa/packaging/issues/1565">#1565</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/b8ecefd3f425c09d0e843b9263314a5d51a3e276"><code>b8ecefd</code></a> perf(ranges): reuse the least version above a boundary (<a href="https://redirect.github.com/pypa/packaging/issues/1563">#1563</a>)</li>
<li><a href="https://github.com/pypa/packaging/commit/dbddf5b01212e6aa431554f22320832bf3e48d2b"><code>dbddf5b</code></a> perf(ranges): skip unused local boundaries in specifier conversion (<a href="https://redirect.github.com/pypa/packaging/issues/1562">#1562</a>)</li>
<li>Additional commits viewable in <a href="https://github.com/pypa/packaging/compare/26.3...26.4">compare view</a></li>
</ul>
</details>
<br />

Updates `pyyaml` from 6.0.3 to 6.0.4
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/yaml/pyyaml/releases">pyyaml's releases</a>.</em></p>
<blockquote>
<h2>6.0.4</h2>
<h2>What's Changed</h2>
<ul>
<li>Added support for Python 3.15.</li>
<li>Dropped support for EoL Python 3.8, 3.9.</li>
<li>Fixed exponential merge key expansion (<a href="https://redirect.github.com/yaml/pyyaml/issues/937">#937</a>).</li>
<li>Exposed libyaml 0.2.6 recursion control API (<a href="https://redirect.github.com/yaml/pyyaml/issues/1010">#1010</a>) - no-op when missing.</li>
<li>Bumped wheel builds to libyaml 0.2.6.</li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/yaml/pyyaml/compare/6.0.3...6.0.4">https://github.com/yaml/pyyaml/compare/6.0.3...6.0.4</a></p>
</blockquote>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/yaml/pyyaml/blob/6.0.4/CHANGES">pyyaml's changelog</a>.</em></p>
<blockquote>
<p>6.0.4 (2026-11-20)</p>
<ul>
<li><a href="https://redirect.github.com/yaml/pyyaml/pull/937">yaml/pyyaml#937</a> -- Fix merge key performance</li>
<li><a href="https://redirect.github.com/yaml/pyyaml/pull/1010">yaml/pyyaml#1010</a> -- Expose libyaml recursion control API (no-op on libyaml &lt; 0.2.6)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/yaml/pyyaml/commit/575f0e87bcc3b95f4df8da4aaddb0bef4e4553fc"><code>575f0e8</code></a> Release 6.0.4 (<a href="https://redirect.github.com/yaml/pyyaml/issues/1012">#1012</a>)</li>
<li><a href="https://github.com/yaml/pyyaml/commit/36a9c4f95d641e49f09c8db23a24d0adedd94fea"><code>36a9c4f</code></a> Dos in merge key (<a href="https://redirect.github.com/yaml/pyyaml/issues/937">#937</a>) (<a href="https://redirect.github.com/yaml/pyyaml/issues/1011">#1011</a>)</li>
<li><a href="https://github.com/yaml/pyyaml/commit/124810b9e368ed24a7c3f6245064a84d35eaf584"><code>124810b</code></a> Expose/test libyaml recursion controls (<a href="https://redirect.github.com/yaml/pyyaml/issues/1010">#1010</a>)</li>
<li><a href="https://github.com/yaml/pyyaml/commit/98d4a6b35ea3055fb04a989df842b215ff09520f"><code>98d4a6b</code></a> Minimal CI refresh for 3.15 (<a href="https://redirect.github.com/yaml/pyyaml/issues/971">#971</a>)</li>
<li>See full diff in <a href="https://github.com/yaml/pyyaml/compare/6.0.3...6.0.4">compare view</a></li>
</ul>
</details>
<br />

Updates `coverage` from 7.17.3 to 7.17.5
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/coveragepy/coveragepy/releases">coverage's releases</a>.</em></p>
<blockquote>
<h2>7.17.5</h2>
<h2>Version 7.17.5 — 2026-11-23</h2>
<ul>
<li>Fix: the reporting commands (<code>report</code>, <code>html</code>, <code>xml</code>, <code>json</code>, <code>lcov</code>, and <code>annotate</code>) used to put the current directory first on <code>sys.path</code>, to let plugins import local files. Now the current directory is added only if plugins are configured, and at the end of <code>sys.path</code>, so local files can’t replace other modules.</li>
<li>Fix: local plugins interfered with <code>erase</code> and <code>combine</code> as reported in <a href="https://redirect.github.com/coveragepy/coveragepy/issues/1726">issue 1726</a>. This is now fixed (<a href="https://redirect.github.com/coveragepy/coveragepy/pull/2253">pull 2253</a>).</li>
<li>Fix: with the sysmon core on Python 3.14, starting and stopping a second Coverage object stopped the first one from measuring code it had already run. Closes <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2302">issue 2302</a>.</li>
<li>Fix: combining data files failed with “Conflicting file tracer name” when one data file only listed a file without measuring it (as unexecuted source files are) and another measured the same file with a plugin. This happened in pytest-cov’s distributed testing. Now a file with no measurements doesn’t conflict with a plugin’s measurements. Fixes <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2358">issue 2358</a>.</li>
<li>Fix: saving data while another thread started measuring a new file handled by a plugin could fail with “dictionary changed size during iteration”. Fixed in <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2382">pull 2382</a>.</li>
<li>Fix: a keyboard interrupt at just the wrong moment could leave a lock locked and prevent saving data, as reported in <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2383">issue 2383</a>. This is now fixed (<a href="https://redirect.github.com/coveragepy/coveragepy/pull/2396">pull 2396</a>).</li>
</ul>
<p>:arrow_right:  PyPI page: <a href="https://pypi.org/project/coverage/7.17.5">coverage 7.17.5</a>.
:arrow_right:  To install: <code>python3 -m pip install coverage==7.17.5</code></p>
<h2>7.17.4</h2>
<h2>Version 7.17.4 — 2026-11-20</h2>
<ul>
<li>Fix: since 7.13.1, a parallel data file could be named with the hash of different data than it held, for example when nbval records a notebook’s coverage into pytest-cov’s data file. Combining could then skip it as a duplicate and lose its data. Now the hash comes from the data in the file when it is saved. Fixes <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2370">issue 2370</a> with <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2387">pull 2387</a>.</li>
<li>Fix: lines or arcs recorded by other threads while data was being flushed (for example during <code>Coverage.get_data()</code>, <code>Coverage.save()</code>, or dynamic context switches) could be lost. This is now fixed, closing <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2384">issue 2384</a>.</li>
<li>Fix: on Python 3.14 with the pure-Python tracer (<code>COVERAGE_CORE=pytrace</code>) and branch measurement, a function that returned right after an <code>except*</code> handler recorded an arc with no line number. Reporting on the data then failed with a <code>TypeError</code>. Now that arc is not recorded. <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2403">pull 2403</a>.</li>
<li>Fix: in the JSON report with <code>show_contexts</code>, each function and class had the contexts for every line in the file. Now they only have the contexts for their own lines. Closes <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2374">issue 2374</a>.</li>
<li>The first entry in a <code>[paths]</code> list is the result path, and must be an actual file path. If it contained wildcards, the rule could never be used and was silently ignored. It is now reported as a configuration error. Closes <a href="https://redirect.github.com/coveragepy/coveragepy/issues/1531">issue 1531</a>.</li>
<li>Fix: a configuration file (<code>.coveragerc</code>, <code>setup.cfg</code>, <code>tox.ini</code> or <code>pyproject.toml</code>) saved with a UTF-8 byte order mark couldn’t be read. Now a leading BOM is ignored. <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2388">pull 2388</a>.</li>
</ul>
<p>:arrow_right:  PyPI page: <a href="https://pypi.org/project/coverage/7.17.4">coverage 7.17.4</a>.
:arrow_right:  To install: <code>python3 -m pip install coverage==7.17.4</code></p>
</blockquote>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/coveragepy/coveragepy/blob/main/CHANGES.rst">coverage's changelog</a>.</em></p>
<blockquote>
<h2>Version 7.17.5 — 2026-11-23</h2>
<ul>
<li>
<p>Fix: the reporting commands (<code>report</code>, <code>html</code>, <code>xml</code>, <code>json</code>,
<code>lcov</code>, and <code>annotate</code>) used to put the current directory first on
<code>sys.path</code>, to let plugins import local files.  Now the current directory
is added only if plugins are configured, and at the end of <code>sys.path</code>, so
local files can't replace other modules.</p>
</li>
<li>
<p>Fix: local plugins interfered with <code>erase</code> and <code>combine</code> as reported in
<code>issue 1726</code>_ and <code>issue 1979</code><em>. This is now fixed (<code>pull 2253</code></em>).</p>
</li>
<li>
<p>Fix: with the sysmon core on Python 3.14, starting and stopping a second
Coverage object stopped the first one from measuring code it had already
run. Closes <code>issue 2302</code>_.</p>
</li>
<li>
<p>Fix: combining data files failed with &quot;Conflicting file tracer name&quot; when
one data file only listed a file without measuring it (as unexecuted source
files are) and another measured the same file with a plugin. This happened
in pytest-cov's distributed testing.  Now a file with no measurements doesn't
conflict with a plugin's measurements.  Fixes <code>issue 2358</code>_.</p>
</li>
<li>
<p>Fix: saving data while another thread started measuring a new file handled
by a plugin could fail with &quot;dictionary changed size during iteration&quot;.
Fixed in <code>pull 2382</code>_.</p>
</li>
<li>
<p>Fix: a keyboard interrupt at just the wrong moment could leave a lock locked
and prevent saving data, as reported in <code>issue 2383</code><em>. This is now fixed
(<code>pull 2396</code></em>).</p>
</li>
</ul>
<p>.. _issue 1726: <a href="https://redirect.github.com/coveragepy/coveragepy/issues/1726">coveragepy/coveragepy#1726</a>
.. _issue 1979: <a href="https://redirect.github.com/coveragepy/coveragepy/issues/1979">coveragepy/coveragepy#1979</a>
.. _pull 2253: <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2253">coveragepy/coveragepy#2253</a>
.. _issue 2302: <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2302">coveragepy/coveragepy#2302</a>
.. _issue 2358: <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2358">coveragepy/coveragepy#2358</a>
.. _pull 2382: <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2382">coveragepy/coveragepy#2382</a>
.. _issue 2383: <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2383">coveragepy/coveragepy#2383</a>
.. _pull 2396: <a href="https://redirect.github.com/coveragepy/coveragepy/pull/2396">coveragepy/coveragepy#2396</a></p>
<p>.. _changelog-7.17.4:</p>
<h2>Version 7.17.4 — 2026-11-20</h2>
<ul>
<li>Fix: since 7.13.1, a parallel data file could be named with the hash of
different data than it held, for example when nbval records a notebook's
coverage into pytest-cov's data file. Combining could then skip it as a
duplicate and lose its data. Now the hash comes from the data in the file
when it is saved. Fixes <code>issue 2370</code>_ with <code>pull 2387</code>_.</li>
</ul>
<!-- raw HTML omitted -->
</blockquote>
<p>... (truncated)</p>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/coveragepy/coveragepy/commit/f1a83cfad76a17d72b0fc44d46815ae96ac3ebf6"><code>f1a83cf</code></a> docs: sample HTML for 7.17.5</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/fb2a44710c2c452d60ae0eef3cb145bceabd4dbd"><code>fb2a447</code></a> docs: prep for 7.17.5</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/bde95fa6b438365125bda5a300020305c09833bd"><code>bde95fa</code></a> fix: prevent a metacov deadlock</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/0d6501edfb1e809aa8b39a49a23c6faaa22f207f"><code>0d6501e</code></a> ci: always measure metacov in the testsuite, drop metacov as separate jobs</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/bc42cc34c6cfb9ef78d4a46cd0ab4d5746a58aa1"><code>bc42cc3</code></a> Fix: local plugins are importable for erase and combine <a href="https://redirect.github.com/coveragepy/coveragepy/issues/1726">#1726</a> (<a href="https://redirect.github.com/coveragepy/coveragepy/issues/2253">#2253</a>)</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/2e689bacb9c35c85c266c0852f7e1cbe505c4ac0"><code>2e689ba</code></a> fix: plugins should have the current dir at the end of sys.path</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/f521f630a85b28ef89129b0104496bc0d5f658c6"><code>f521f63</code></a> build: misc action cleanups</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/e3e2646068b4743eddb010cb9af7e8f94de8ef3d"><code>e3e2646</code></a> build: a final step in coverage.yml to require</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/ae0735c6048b41f419ee35b23051e563c31101ad"><code>ae0735c</code></a> fix: keep measuring seen code after a nested sysmon Coverage stops <a href="https://redirect.github.com/coveragepy/coveragepy/issues/2302">#2302</a> (<a href="https://redirect.github.com/coveragepy/coveragepy/issues/2410">#2410</a>)</li>
<li><a href="https://github.com/coveragepy/coveragepy/commit/a538aa9f34e3a94ba504505c70c0256974086102"><code>a538aa9</code></a> test: replace two slow tests with a focused mocking test</li>
<li>Additional commits viewable in <a href="https://github.com/coveragepy/coveragepy/compare/7.17.3...7.17.5">compare view</a></li>
</ul>
</details>
<br />

Updates `py-spy` from 0.4.3 to 0.4.4
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/benfred/py-spy/releases">py-spy's releases</a>.</em></p>
<blockquote>
<h2>v0.4.4</h2>
<h2>Changes</h2>
<h2>🚀 Features</h2>
<ul>
<li>Add support for free-threaded python interpreters <a href="https://github.com/benfred"><code>@benfred</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/905">#905</a>)</li>
<li>use <code>base_frame</code> to avoid sampling partial frames <a href="https://github.com/benfred"><code>@benfred</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/911">#911</a>)</li>
<li>Add optional type checks for code, string and dict objects <a href="https://github.com/korniltsev-grafanista"><code>@korniltsev-grafanista</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/885">#885</a>)</li>
</ul>
<h2>🐛 Bug Fixes</h2>
<ul>
<li>Fix panic on FreeBSD: don't read the <code>nonblocking</code> flag when it isn't defined <a href="https://github.com/KGuillemot"><code>@KGuillemot</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/903">#903</a>)</li>
<li>Avoid aborts when scanning empty interpreter sections <a href="https://github.com/theomonnom"><code>@theomonnom</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/907">#907</a>)</li>
</ul>
<h2>🧰 Maintenance</h2>
<ul>
<li>publish to pypi using trusted publisher <a href="https://github.com/benfred"><code>@benfred</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/912">#912</a>)</li>
<li>Re-enable tests in CI for freebsd <a href="https://github.com/benfred"><code>@benfred</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/910">#910</a>)</li>
<li>Refactor interpreter macros <a href="https://github.com/benfred"><code>@benfred</code></a> (<a href="https://redirect.github.com/benfred/py-spy/issues/904">#904</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/benfred/py-spy/commit/dd52a68d37ffc8eb7a2b6da02f3c9c21dec0a043"><code>dd52a68</code></a> use dist/ folder for wheels in pypi release</li>
<li><a href="https://github.com/benfred/py-spy/commit/3adf66299810bc153e3fb20641342579bda5f1d3"><code>3adf662</code></a> Fix pypi deployment</li>
<li><a href="https://github.com/benfred/py-spy/commit/dd9b1b5dd6f22f7047e8d79b6b59e164a37a1275"><code>dd9b1b5</code></a> Bump version: 0.4.3 → 0.4.4</li>
<li><a href="https://github.com/benfred/py-spy/commit/56d7cab50f05b41c492afea64e6f3f00436d09a1"><code>56d7cab</code></a> publish to pypi using trusted publisher (<a href="https://redirect.github.com/benfred/py-spy/issues/912">#912</a>)</li>
<li><a href="https://github.com/benfred/py-spy/commit/f02c2195ddee2cc26853970dde06a5b9cf8d15f8"><code>f02c219</code></a> use <code>base_frame</code> to avoid sampling partial frames (<a href="https://redirect.github.com/benfred/py-spy/issues/911">#911</a>)</li>
<li><a href="https://github.com/benfred/py-spy/commit/a2ae758b893f41925ec31d5de2659c3d655534a1"><code>a2ae758</code></a> Add support for free-threaded python interpreters (<a href="https://redirect.github.com/benfred/py-spy/issues/905">#905</a>)</li>
<li><a href="https://github.com/benfred/py-spy/commit/d62c5ec01e0f77507bd657b908453314d114d14e"><code>d62c5ec</code></a> Avoid console layout underflow in small terminals (<a href="https://redirect.github.com/benfred/py-spy/issues/897">#897</a>)</li>
<li><a href="https://github.com/benfred/py-spy/commit/b6b66c91194ba2ca6b610937c5962a3e1ba4c8c8"><code>b6b66c9</code></a> Re-enable tests in CI for freebsd (<a href="https://redirect.github.com/benfred/py-spy/issues/910">#910</a>)</li>
<li><a href="https://github.com/benfred/py-spy/commit/f382a5cead1a09a970bf26b93f5c755b3b140782"><code>f382a5c</code></a> Fix panic on FreeBSD when reading undefined nonblocking flag (<a href="https://redirect.github.com/benfred/py-spy/issues/903">#903</a>)</li>
<li><a href="https://github.com/benfred/py-spy/commit/b36c8daf2b653beed82b0446f8da1b372081bc17"><code>b36c8da</code></a> Fix empty interpreter section scans (<a href="https://redirect.github.com/benfred/py-spy/issues/907">#907</a>)</li>
<li>Additional commits viewable in <a href="https://github.com/benfred/py-spy/compare/v0.4.3...v0.4.4">compare view</a></li>
</ul>
</details>
<br />

Updates `boto3` from 1.44.6 to 1.44.12
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/boto/boto3/commit/24b4c5d4f048cb4b4f0136ab403104fc62679141"><code>24b4c5d</code></a> Merge branch 'release-1.44.12'</li>
<li><a href="https://github.com/boto/boto3/commit/b042d4355f2d6381a48e82d18aa77f3b6d4b4b87"><code>b042d43</code></a> Bumping version to 1.44.12</li>
<li><a href="https://github.com/boto/boto3/commit/c083a89f704c43c22aee61558bf2be23d39b7522"><code>c083a89</code></a> Add changelog entries from botocore</li>
<li><a href="https://github.com/boto/boto3/commit/90060c7df787e8ffb731f8349adb8d77c5c66c8d"><code>90060c7</code></a> Bump <a href="https://github.com/astral-sh/ruff-pre-commit">https://github.com/astral-sh/ruff-pre-commit</a> (<a href="https://redirect.github.com/boto/boto3/issues/4882">#4882</a>)</li>
<li><a href="https://github.com/boto/boto3/commit/dbbc247c89f151210bbf317926ec622adef02441"><code>dbbc247</code></a> Merge branch 'release-1.44.11'</li>
<li><a href="https://github.com/boto/boto3/commit/a0eb97d2bd10fa51b7ec212609acb1c6160f6998"><code>a0eb97d</code></a> Merge branch 'release-1.44.11' into develop</li>
<li><a href="https://github.com/boto/boto3/commit/e57ba43a8f23ebcb6a4f4224a49e2cde641f9f97"><code>e57ba43</code></a> Bumping version to 1.44.11</li>
<li><a href="https://github.com/boto/boto3/commit/386eb79340325fbe0c09bc06cfd7f723b9202daa"><code>386eb79</code></a> Add changelog entries from botocore</li>
<li><a href="https://github.com/boto/boto3/commit/bfd0de84dccda41362ec8df8edeced61f198f643"><code>bfd0de8</code></a> Merge branch 'release-1.44.10'</li>
<li><a href="https://github.com/boto/boto3/commit/b0ef46593f8352036d9280e2383b42ac7bc7aad5"><code>b0ef465</code></a> Merge branch 'release-1.44.10' into develop</li>
<li>Additional commits viewable in <a href="https://github.com/boto/boto3/compare/1.44.6...1.44.12">compare view</a></li>
</ul>
</details>
<br />

Updates `botocore` from 1.44.6 to 1.44.12
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/boto/botocore/commit/7567ad062de613f1bef2e0643d88afcd81d4bc1e"><code>7567ad0</code></a> Merge branch 'release-1.44.12'</li>
<li><a href="https://github.com/boto/botocore/commit/c687825c57d3df31494b6f0648a208255c355fb8"><code>c687825</code></a> Bumping version to 1.44.12</li>
<li><a href="https://github.com/boto/botocore/commit/2750bf6f9cfe4be54f4237b442c188570e232522"><code>2750bf6</code></a> Update endpoints model</li>
<li><a href="https://github.com/boto/botocore/commit/00e12f26f151115bdf6839461817517f6540449b"><code>00e12f2</code></a> Update to latest models</li>
<li><a href="https://github.com/boto/botocore/commit/81ad531e23909bd2eb8ded56922dff58418a9155"><code>81ad531</code></a> Merge branch 'release-1.44.11'</li>
<li><a href="https://github.com/boto/botocore/commit/68f3a2f1aef2510407337b15617c9ab19c20dc3c"><code>68f3a2f</code></a> Merge branch 'release-1.44.11' into develop</li>
<li><a href="https://github.com/boto/botocore/commit/45a29ce4a484348158f39f35ff31d2aeb5fe2f4d"><code>45a29ce</code></a> Bumping version to 1.44.11</li>
<li><a href="https://github.com/boto/botocore/commit/fa80f099205fe9747be6e8795a171d17d6124a96"><code>fa80f09</code></a> Update to latest models</li>
<li><a href="https://github.com/boto/botocore/commit/5ec69571aeb5193aa00ebed65364ec62366b868f"><code>5ec6957</code></a> Merge branch 'release-1.44.10'</li>
<li><a href="https://github.com/boto/botocore/commit/46769abea2be90031e2dbc44e86d7feae9b93819"><code>46769ab</code></a> Merge branch 'release-1.44.10' into develop</li>
<li>Additional commits viewable in <a href="https://github.com/boto/botocore/compare/1.44.6...1.44.12">compare view</a></li>
</ul>
</details>
<br />

Updates `certifi` from 2026.10.23 to 2026.11.20
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/certifi/python-certifi/commit/bf6a4859116b0cba96673893e394298bbe529b1f"><code>bf6a485</code></a> 2026.11.20 (<a href="https://redirect.github.com/certifi/python-certifi/issues/454">#454</a>)</li>
<li><a href="https://github.com/certifi/python-certifi/commit/0a9229b1d3dd10b6b6eb745dad2054919b86559f"><code>0a9229b</code></a> Bump pypa/gh-action-pypi-publish from 1.14.2 to 1.14.3 (<a href="https://redirect.github.com/certifi/python-certifi/issues/447">#447</a>)</li>
<li><a href="https://github.com/certifi/python-certifi/commit/f7ea3965bd9f1f8f80c8e2b8431a9774a00c00d5"><code>f7ea396</code></a> Bump actions/setup-python from 7.0.0 to 7.1.0 (<a href="https://redirect.github.com/certifi/python-certifi/issues/448">#448</a>)</li>
<li><a href="https://github.com/certifi/python-certifi/commit/a24e4b35d2136e4ffd4550019ef20ab12df86622"><code>a24e4b3</code></a> attempt to fix CI (<a href="https://redirect.github.com/certifi/python-certifi/issues/455">#455</a>)</li>
<li><a href="https://github.com/certifi/python-certifi/commit/ca446ca404ff3b962a0193f36e03d1eabb231968"><code>ca446ca</code></a> Bump peter-evans/create-pull-request from 8.1.1 to 8.1.2 (<a href="https://redirect.github.com/certifi/python-certifi/issues/450">#450</a>)</li>
<li><a href="https://github.com/certifi/python-certifi/commit/b71b898632759b30c6c309aa663f0b8f53bbe13a"><code>b71b898</code></a> Test on Python 3.16-dev (<a href="https://redirect.github.com/certifi/python-certifi/issues/449">#449</a>)</li>
<li><a href="https://github.com/certifi/python-certifi/commit/c463746147ee894635ba5f67bab4bddff53abee2"><code>c463746</code></a> Test Python 3.15 final (<a href="https://redirect.github.com/certifi/python-certifi/issues/446">#446</a>)</li>
<li>See full diff in <a href="https://github.com/certifi/python-certifi/compare/2026.10.23...2026.11.20">compare view</a></li>
</ul>
</details>
<br />

Updates `charset-normalizer` from 3.5.2 to 3.5.3
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/jawah/charset_normalizer/releases">charset-normalizer's releases</a>.</em></p>
<blockquote>
<h2>Version 3.5.3</h2>
<h2><a href="https://github.com/Ousret/charset_normalizer/compare/3.5.2...3.5.3">3.5.3</a> (2026-11-23)</h2>
<h3>Changed</h3>
<ul>
<li>Faster noise scoring in both the pure-Python and Cython implementations by reusing
Unicode character properties. The Cython extensions also speed up language ranking
and checks for suspicious transitions between Unicode blocks.</li>
<li>Reduced detection overhead by skipping redundant UTF-8 sample alignment checks and
repeated logging checks when tracing is disabled.</li>
<li>Raised the setuptools upper bound to <code>&lt;84.3</code>, allowing source builds with setuptools
84.1 and 84.2. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/828">#828</a>)</li>
</ul>
<h3>Fixed</h3>
<ul>
<li>Fixed detection of registered multibyte codecs when a sample boundary splits a character.
The detector now strictly decodes the full input with the custom codec before sampling
the resulting text.</li>
<li>Kept single-byte candidates in consideration when a Chinese, Japanese or Korean
decoding has measurable noise and no matching language.</li>
<li>Recognized ASCII information separators (<code>0x1C</code> through <code>0x1F</code>) as whitespace when
scoring text, including record-separated JSON. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/821">#821</a>)</li>
<li>Removed the leading GB18030 signature from lazily decoded matches on large inputs. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/820">#820</a>)</li>
<li>Fixed UTF-7 text with a signature being misidentified as ASCII when a sample
started in the middle of a long encoded sequence. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/839">#839</a>)</li>
<li>Fixed language detection returning names such as <code>English—</code> when only an alternative
language profile met the coherence threshold. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/823">#823</a>)</li>
<li><code>CharsetMatch.output()</code> now updates a UTF-8 declaration when transcoding to another
encoding and preserves the last successful output if a later conversion fails. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/819">#819</a>, <a href="https://redirect.github.com/jawah/charset_normalizer/issues/814">#814</a>)</li>
<li>The legacy <code>detect()</code> function now reports <code>ISO-8859-1</code> for Latin-1 by default. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/813">#813</a>)</li>
<li>Both <code>python -m charset_normalizer</code> and <code>python -m charset_normalizer.cli</code> now
propagate the CLI exit status. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/817">#817</a>)</li>
<li>CLI JSON output with <code>--with-alternative</code> now always uses a top-level array,
including for a single result or a file with no match. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/822">#822</a>)</li>
<li><code>normalizer --normalize</code> now appends the detected encoding to extensionless
filenames when creating a copy (for example, <code>README</code> becomes <code>README.cp1252</code>). (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/838">#838</a>)</li>
<li>Excluded Python 3.16's <code>utf_7_imap</code> mailbox codec from detection to prevent
errors when probing unrelated encodings. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/825">#825</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/jawah/charset_normalizer/blob/master/CHANGELOG.md">charset-normalizer's changelog</a>.</em></p>
<blockquote>
<h2><a href="https://github.com/Ousret/charset_normalizer/compare/3.5.2...3.5.3">3.5.3</a> (2026-11-23)</h2>
<h3>Changed</h3>
<ul>
<li>Faster noise scoring in both the pure-Python and Cython implementations by reusing
Unicode character properties. The Cython extensions also speed up language ranking
and checks for suspicious transitions between Unicode blocks.</li>
<li>Reduced detection overhead by skipping redundant UTF-8 sample alignment checks and
repeated logging checks when tracing is disabled.</li>
<li>Raised the setuptools upper bound to <code>&lt;84.3</code>, allowing source builds with setuptools
84.1 and 84.2. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/828">#828</a>)</li>
</ul>
<h3>Fixed</h3>
<ul>
<li>Fixed detection of registered multibyte codecs when a sample boundary splits a character.
The detector now strictly decodes the full input with the custom codec before sampling
the resulting text.</li>
<li>Kept single-byte candidates in consideration when a Chinese, Japanese or Korean
decoding has measurable noise and no matching language.</li>
<li>Recognized ASCII information separators (<code>0x1C</code> through <code>0x1F</code>) as whitespace when
scoring text, including record-separated JSON. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/821">#821</a>)</li>
<li>Removed the leading GB18030 signature from lazily decoded matches on large inputs. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/820">#820</a>)</li>
<li>Fixed UTF-7 text with a signature being misidentified as ASCII when a sample
started in the middle of a long encoded sequence. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/839">#839</a>)</li>
<li>Fixed language detection returning names such as <code>English—</code> when only an alternative
language profile met the coherence threshold. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/823">#823</a>)</li>
<li><code>CharsetMatch.output()</code> now updates a UTF-8 declaration when transcoding to another
encoding and preserves the last successful output if a later conversion fails. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/819">#819</a>, <a href="https://redirect.github.com/jawah/charset_normalizer/issues/814">#814</a>)</li>
<li>The legacy <code>detect()</code> function now reports <code>ISO-8859-1</code> for Latin-1 by default. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/813">#813</a>)</li>
<li>Both <code>python -m charset_normalizer</code> and <code>python -m charset_normalizer.cli</code> now
propagate the CLI exit status. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/817">#817</a>)</li>
<li>CLI JSON output with <code>--with-alternative</code> now always uses a top-level array,
including for a single result or a file with no match. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/822">#822</a>)</li>
<li><code>normalizer --normalize</code> now appends the detected encoding to extensionless
filenames when creating a copy (for example, <code>README</code> becomes <code>README.cp1252</code>). (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/838">#838</a>)</li>
<li>Excluded Python 3.16's <code>utf_7_imap</code> mailbox codec from detection to prevent
errors when probing unrelated encodings. (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/825">#825</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/jawah/charset_normalizer/commit/0b45fe26ec06006533c4b038fe239a01957e9d71"><code>0b45fe2</code></a> chore: release 3.5.3 (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/843">#843</a>)</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/6f5ffe3ecdd853a618cdd30e4582968df7c3a431"><code>6f5ffe3</code></a> chore(deps): bump pypa/cibuildwheel from 4.2.1 to 4.3.5 (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/831">#831</a>)</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/63a18e50703da8a430ad054b938035aed124b457"><code>63a18e5</code></a> chore(deps): bump actions/setup-python from 7.0.0 to 7.1.0 (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/832">#832</a>)</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/d5309e6b1e992c5d6cdbeb13b0049e7dbb932d13"><code>d5309e6</code></a> Fix --normalize output name for files without an extension (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/838">#838</a>)</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/9c196dff9476a467e145c7f4c81622514042a165"><code>9c196df</code></a> Sample UTF-7 chunks from the decoded payload (<a href="https://redirect.github.com/jawah/charset_normalizer/issues/839">#839</a>)</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/c6b05568fdd32c3e24ca81451b97956378d52270"><code>c6b0556</code></a> chore(ci): reorder steps deps chain</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/a9c5126b246deacb04a5b91eae5320a8267c73a0"><code>a9c5126</code></a> chore(ci): fix cibw test command</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/c65b72b2fbfb9d244408afeb1da24935fd4b3271"><code>c65b72b</code></a> Merge pull request <a href="https://redirect.github.com/jawah/charset_normalizer/issues/842">#842</a> from jawah/pre-v3.5.3</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/7abdb209a7abf99e123404ecb246dc6cd3a2d9cc"><code>7abdb20</code></a> chore: draft pending 3.5.3 changelog entries</li>
<li><a href="https://github.com/jawah/charset_normalizer/commit/82b1692c92b6fc62438d6fbc4542b51176a8f22c"><code>82b1692</code></a> docs: update README</li>
<li>Additional commits viewable in <a href="https://github.com/jawah/charset_normalizer/compare/3.5.2...3.5.3">compare view</a></li>
</ul>
</details>
<br />

Updates `cronsim` from 2.8 to 2.9
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/cuu508/cronsim/releases">cronsim's releases</a>.</em></p>
<blockquote>
<h2>2.9</h2>
<ul>
<li>Fix the parsing of single-item intervals with step (<a href="https://redirect.github.com/cuu508/cronsim/issues/11">#11</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/cuu508/cronsim/blob/main/CHANGELOG.md">cronsim's changelog</a>.</em></p>
<blockquote>
<h2>2.9 - 2026-11-23</h2>
<ul>
<li>Fix the parsing of single-item intervals with step (<a href="https://redirect.github.com/cuu508/cronsim/issues/11">#11</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/cuu508/cronsim/commit/8cb25991fc011510f681d8ddb1ebb6b2b903f8ba"><code>8cb2599</code></a> Fix the parsing of single-item intervals with step</li>
<li>See full diff in <a href="https://github.com/cuu508/cronsim/compare/2.8...2.9">compare view</a></li>
</ul>
</details>
<br />

Updates `grpcio` from 1.85.3 to 1.85.4
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/grpc/grpc/releases">grpcio's releases</a>.</em></p>
<blockquote>
<h2>Release v1.85.4</h2>
<p>This is release gRPC Core 1.85.4 (googol).</p>
<p>For gRPC documentation, see <a href="https://grpc.io/">grpc.io</a>. For previous releases, see <a href="https://github.com/grpc/grpc/releases">Releases</a>.</p>
<p>This release contains refinements, improvements, and bug fixes.</p>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/grpc/grpc/commit/ee6c934222c4ad96bbec18845c4d8e8762983189"><code>ee6c934</code></a> [Release] Bump version to 1.85.4 (on v1.85.x branch) (<a href="https://redirect.github.com/grpc/grpc/issues/43998">#43998</a>)</li>
<li><a href="https://github.com/grpc/grpc/commit/50df1bd391221effe7c888a1a269fc3a333081bd"><code>50df1bd</code></a> [Backport][v1.85.x][Autosharding-LB] Gate autosharding LB policy registration...</li>
<li><a href="https://github.com/grpc/grpc/commit/f2d5c50aab17fb4465fff7c240c8d7516ef07104"><code>f2d5c50</code></a> [call creds] add experimental env var guarding the RAB functionality (back-po...</li>
<li>See full diff in <a href="https://github.com/grpc/grpc/compare/v1.85.3...v1.85.4">compare view</a></li>
</ul>
</details>
<br />

Updates `hass-nabucasa` from 2.8.1 to 2.9.0
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/NabuCasa/hass-nabucasa/releases">hass-nabucasa's releases</a>.</em></p>
<blockquote>
<h2>2.9.0</h2>
<h2>What's Changed</h2>
<ul>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1232">#1232</a> Better handling for disconnects while sending Google reports <a href="https://github.com/javitonino"><code>@javitonino</code></a></li>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1235">#1235</a> Back off certificate retries when loading the remote backend <a href="https://github.com/javitonino"><code>@javitonino</code></a></li>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1242">#1242</a> Correctly apply is_cloud_request to connection handlers <a href="https://github.com/javitonino"><code>@javitonino</code></a></li>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1236">#1236</a> Support client certificates in remote connections <a href="https://github.com/javitonino"><code>@javitonino</code></a></li>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1237">#1237</a> Order wildcard domains <a href="https://github.com/javitonino"><code>@javitonino</code></a></li>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1234">#1234</a> Read certificate renewal periods from ARI <a href="https://github.com/javitonino"><code>@javitonino</code></a></li>
</ul>
<h2>Dependencies</h2>
<ul>
<li><a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1240">#1240</a> Migrate Renovate config @<a href="https://github.com/apps/renovate">renovate[bot]</a></li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/3c13843caf6d77d6799a6cd911955ed4f981f8bf"><code>3c13843</code></a> Read certificate renewal periods from ARI (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1234">#1234</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/7c78467115cec5a5e8821ea0aa0b5e679a447d97"><code>7c78467</code></a> Order wildcard domains for *.xxx.ui.nabucasa.com (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1237">#1237</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/72ca728449db54a3551cfeeb6847a4c3a0e91884"><code>72ca728</code></a> Migrate config renovate.json (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1240">#1240</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/aac25ffe2ecda53f42152052b51ae23ea32d2a08"><code>aac25ff</code></a> Support client certificates in remote connections (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1236">#1236</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/aa61ca81ac82e181e7e1c0c89deaf45f10cea1dd"><code>aa61ca8</code></a> Correctly apply is_cloud_request to connection handlers (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1242">#1242</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/dd45239d0ff2dd4e0b8516b81bcb965aa5340b29"><code>dd45239</code></a> Back off certificate issuance retries when loading the remote backend (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1235">#1235</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/c772311837934c39c2deee28106cca756636efc0"><code>c772311</code></a> Do not redirect to archived forum (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1233">#1233</a>)</li>
<li><a href="https://github.com/NabuCasa/hass-nabucasa/commit/db1b2d00f8912edd081bec0829369dbc589aa375"><code>db1b2d0</code></a> Better handling for disconnects while sending Google reports (<a href="https://redirect.github.com/NabuCasa/hass-nabucasa/issues/1232">#1232</a>)</li>
<li>See full diff in <a href="https://github.com/NabuCasa/hass-nabucasa/compare/2.8.1...2.9.0">compare view</a></li>
</ul>
</details>
<br />

Updates `homeassistant` from 2026.11.2 to 2026.11.3
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/home-assistant/core/releases">homeassistant's releases</a>.</em></p>
<blockquote>
<h2>2026.11.3</h2>
<ul>
<li>Fix add_bonus_time selector range in Nintendo Parental Controls ([<a href="https://github.com/theSiegs"><code>@theSiegs</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/192891">#192891</a>) ([nintendo_parental_controls docs])</li>
<li>Re-login Vodafone Station on session expired by the router ([<a href="https://github.com/chemelli74"><code>@chemelli74</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193102">#193102</a>) ([vodafone_station docs])</li>
<li>Bump aioamazondevices to 17.3.2 ([<a href="https://github.com/jamesonuk"><code>@jamesonuk</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193129">#193129</a>) ([alexa_devices docs]) (dependency)</li>
<li>Disable UniFi polling for unavailable v2 endpoints ([<a href="https://github.com/fermulator"><code>@fermulator</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/188431">#188431</a>) ([unifi docs])</li>
<li>Clear Shelly RPC update progress when the device reconnects ([<a href="https://github.com/thecode"><code>@thecode</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193168">#193168</a>) ([shelly docs])</li>
<li>Revert iometer to 1.0.2 to restore sensor updates ([<a href="https://github.com/jukrebs"><code>@jukrebs</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193267">#193267</a>) ([iometer docs]) (dependency)</li>
<li>Bump earn-e-p1 to 0.4.0 ([<a href="https://github.com/Miggets7"><code>@Miggets7</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193283">#193283</a>) ([earn_e_p1 docs]) (dependency)</li>
<li>Bump earn-e-p1 to 0.4.2 ([<a href="https://github.com/Miggets7"><code>@Miggets7</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193292">#193292</a>) ([earn_e_p1 docs]) (dependency)</li>
<li>Fix Tasmota discovery after a device was removed ([<a href="https://github.com/tux1337"><code>@tux1337</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193290">#193290</a>) ([tasmota docs])</li>
<li>Check the time zone before other core config changes ([<a href="https://github.com/balloob"><code>@balloob</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193306">#193306</a>)</li>
<li>Bump hydroquebec_peak to 0.3.0 ([<a href="https://github.com/Beat-YT"><code>@Beat-YT</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/192960">#192960</a>) ([hydroquebec_peak docs]) (dependency)</li>
<li>Do not log RESTful Command header values ([<a href="https://github.com/DCSBL"><code>@DCSBL</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193394">#193394</a>) ([rest_command docs])</li>
<li>Accept unquoted E.164 phone numbers in twilio_call and clicksend_tts ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193434">#193434</a>) ([clicksend_tts docs]) ([twilio_call docs])</li>
<li>Keep the resolved Marketplace content when the catalog install falls back ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193438">#193438</a>) ([marketplace docs])</li>
<li>Give the Marketplace card gzip the same file mode as the card ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193439">#193439</a>) ([marketplace docs])</li>
<li>Stop re-adding go2rtc streams that have credentials in their URL ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193436">#193436</a>) ([go2rtc docs])</li>
<li>Add SmartThings air conditioners without a demand response status ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193458">#193458</a>) ([smartthings docs])</li>
<li>Allow large response headers when fetching the IndieAuth client_id ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193440">#193440</a>) ([auth docs])</li>
<li>Stop the Tuya MQ thread when Home Assistant stops ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193461">#193461</a>) ([tuya docs])</li>
<li>Store every Blink token refresh, not only the first one ([<a href="https://github.com/frenck"><code>@frenck</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193455">#193455</a>) ([blink docs])</li>
<li>Bump midea-local to 15.2.1 ([<a href="https://github.com/chemelli74"><code>@chemelli74</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193567">#193567</a>) ([midea docs]) (dependency)</li>
<li>Update frontend to 20261028.8 ([<a href="https://github.com/bramkragten"><code>@bramkragten</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193593">#193593</a>) ([frontend docs]) (dependency)</li>
<li>Bump vizaio to 0.7.1 ([<a href="https://github.com/raman325"><code>@raman325</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193637">#193637</a>) ([vizio docs]) (dependency)</li>
<li>Bump pydrawise to 2026.11.0 ([<a href="https://github.com/dknowles2"><code>@dknowles2</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193708">#193708</a>) ([hydrawise docs]) (dependency)</li>
<li>Keep webOS TV volume set when the TV speaker is active ([<a href="https://github.com/thecode"><code>@thecode</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193694">#193694</a>) ([webostv docs])</li>
<li>Bump aiovodafone to 3.3.13 ([<a href="https://github.com/chemelli74"><code>@chemelli74</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193730">#193730</a>) ([vodafone_station docs]) (dependency)</li>
<li>Bump aiowebostv to 1.1.1 ([<a href="https://github.com/thecode"><code>@thecode</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193731">#193731</a>) ([webostv docs]) (dependency)</li>
<li>Fix availability of FRITZ!Box tools profile switches ([<a href="https://github.com/mib1185"><code>@mib1185</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193682">#193682</a>) ([fritz docs])</li>
<li>Skip non-monotonic packets in stream recorder ([<a href="https://github.com/chemelli74"><code>@chemelli74</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193668">#193668</a>) ([stream docs])</li>
<li>Bump modbus-connection to 4.12.8 ([<a href="https://github.com/balloob"><code>@balloob</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193617">#193617</a>) ([modbus docs]) (dependency)</li>
<li>Further reduce API calls in FRITZ!Box tools ([<a href="https://github.com/mib1185"><code>@mib1185</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193680">#193680</a>) ([fritz docs])</li>
<li>Fix initial hvac mode for MQTT climate in optimistic mode ([<a href="https://github.com/jbouwh"><code>@jbouwh</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193626">#193626</a>) ([mqtt docs])</li>
<li>Fix missing SSL option on older FRITZ!Box tools config entries ([<a href="https://github.com/mib1185"><code>@mib1185</code></a>] - <a href="https://redirect.github.com/home-assistant/core/issues/193670">#193670</a>) ([frit...

_Description has been truncated_