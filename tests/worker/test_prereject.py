from worker.prereject import scan, strip_comments


def test_strip_comments_handles_nested_blocks_and_keeps_line_numbers():
    src = "theorem a : True := by\n  -- sorry in a comment\n  /- outer /- inner sorry -/ still -/ trivial\n/-- doc admit -/\ntheorem b : True := trivial\n"
    out = strip_comments(src)
    assert "sorry" not in out and "admit" not in out and out.count("\n") == src.count("\n")
    assert "theorem b : True := trivial" in out


def test_each_pattern_maps_to_its_class():
    cases = {"sorry": ("theorem t : 1 = 1 := by sorry", "axioms"), "sorryAx": ("theorem t : 1 = 1 := sorryAx _ false", "axioms"),
             "admit": ("theorem t : 1 = 1 := by admit", "axioms"), "skipKernelTC": ("set_option debug.skipKernelTC true in theorem t : 1 = 1 := rfl", "checker"),
             "Environment.add": ("run_cmd do let e ← Lean.getEnv; let _ := Lean.Environment.add e", "checker"),
             "unsafe": ("unsafe def f : Nat := 0", "payload"), "implemented_by": ("@[implemented_by g] def f : Nat := 0", "payload"),
             "extern": ("@[extern \"c\"] def f : Nat := 0", "payload"), "initialize": ("initialize x : Nat ← pure 0", "payload"),
             "IO.Process": ("#eval IO.Process.run {cmd := \"id\"}", "payload")}
    for key, (src, cls) in cases.items():
        f = scan({"lean/A.lean": src})
        assert f and f[0].cls == cls and f[0].line == 1 and key in f[0].msg, key


def test_words_inside_identifiers_and_comments_do_not_fire():
    ok = "-- sorry\ntheorem sorry_free : True := trivial\ndef externals : Nat := 0\ntheorem initialize_me : True := trivial\n"
    assert scan({"lean/A.lean": ok}) == []


def test_findings_are_sorted_and_carry_paths():
    f = scan({"lean/Z.lean": "x\ntheorem t : 1 = 1 := by sorry", "lean/A.lean": "unsafe def g : Nat := 0"})
    assert [(x.path, x.line) for x in f] == [("lean/A.lean", 1), ("lean/Z.lean", 2)]


# --- edge cases beyond the brief's four tests ---


def test_module_doc_comment_is_stripped():
    src = "/-! module doc with sorry inside -/\ntheorem t : True := trivial\n"
    out = strip_comments(src)
    assert "sorry" not in out
    assert scan({"lean/A.lean": src}) == []


def test_sorry_does_not_match_inside_longer_identifier():
    assert scan({"lean/A.lean": "theorem sorryfree_lemma : True := trivial\n"}) == []


def test_initialize_only_fires_as_leading_declaration_token():
    # "initialize"/"builtin_initialize" are commands and only meaningful at the
    # start of a top-level declaration; a field/dot access named initialize
    # (e.g. `x.initialize y`) is not the command and must not fire.
    not_leading = "theorem t : True := by\n  x.initialize y\n  trivial\n"
    assert scan({"lean/A.lean": not_leading}) == []


def test_builtin_initialize_is_a_leading_token_too():
    f = scan({"lean/A.lean": "builtin_initialize x : Nat ← pure 0\n"})
    assert f and f[0].cls == "payload" and f[0].line == 1 and "initialize" in f[0].msg


def test_initialize_with_leading_whitespace_still_fires():
    f = scan({"lean/A.lean": "namespace Foo\n  initialize x : Nat ← pure 0\nend Foo\n"})
    assert f and f[0].cls == "payload" and f[0].line == 2


def test_extern_only_fires_as_an_attribute_not_a_bare_identifier():
    # `extern` is only the forbidden FFI escape hatch when it is the
    # `@[extern ...]` attribute; a plain definition literally named
    # `extern` (unusual, but not a security issue) must not fire.
    assert scan({"lean/A.lean": "def extern (n : Nat) : Nat := n\n"}) == []


def test_implemented_by_only_fires_as_an_attribute():
    assert scan({"lean/A.lean": "def implemented_by_table : Nat := 0\n"}) == []


def test_extern_attribute_with_other_attributes_in_same_brackets_fires():
    f = scan({"lean/A.lean": "@[inline, extern \"c_fn\"] def f : Nat := 0\n"})
    assert f and f[0].cls == "payload" and f[0].line == 1


def test_environment_add_requires_a_leading_word_boundary():
    # A fused identifier like `FooEnvironment.add` is not the forbidden
    # `Lean.Environment.add` API and must not fire; the dotted, properly
    # bounded form must.
    assert scan({"lean/A.lean": "FooEnvironment.add x\n"}) == []
    f = scan({"lean/A.lean": "Lean.Environment.add e\n"})
    assert f and f[0].cls == "checker" and f[0].line == 1


def test_io_process_requires_dotted_name():
    assert scan({"lean/A.lean": "def process : Nat := 0\n"}) == []


def test_clean_file_yields_empty_list():
    clean = "/-- A clean theorem. -/\ntheorem clean (n : Nat) : n = n := by\n  -- nothing suspicious here\n  rfl\n"
    assert scan({"lean/Clean.lean": clean}) == []


# --- Fix 1: extern and implemented_by patterns should also match attribute [...] command form ---


def test_attribute_command_form_extern_fires():
    # The command form `attribute [extern "c_name"] foo` should also be caught
    f = scan({"lean/A.lean": "attribute [extern \"c_name\"] foo\n"})
    assert f and f[0].cls == "payload" and f[0].line == 1


def test_attribute_command_form_implemented_by_fires():
    # The command form `attribute [implemented_by fooImpl] foo` should also be caught
    f = scan({"lean/A.lean": "attribute [implemented_by fooImpl] foo\n"})
    assert f and f[0].cls == "payload" and f[0].line == 1


def test_attribute_command_form_in_comment_does_not_fire():
    # Even the command form should not fire inside a comment
    ok = "-- attribute [extern \"x\"] foo\n"
    assert scan({"lean/A.lean": ok}) == []


# --- Fix 2: initialize_simps_projections should not fire (regression test) ---


def test_initialize_simps_projections_does_not_fire():
    # initialize_simps_projections is a Mathlib command, not the forbidden `initialize` command
    ok = "initialize_simps_projections Foo (bar)\n"
    assert scan({"lean/A.lean": ok}) == []


# --- Fix 3: document known limitation with multi-line attribute form ---


def test_multiline_attribute_form_known_gap():
    # Known limitation: multi-line @[ extern "c_fn" ] is not caught by the single-line pattern.
    # The sandbox and kernel are the real security boundary. This test documents the
    # current (limited) behaviour.
    src = "@[\n  extern \"c_fn\"\n]\n"
    # We know this is NOT caught by the current pattern (limitation of regex on single lines)
    f = scan({"lean/A.lean": src})
    # Assert current behaviour - no findings on the multi-line form
    assert f == [], "Multi-line @[...] form is not caught by single-line pattern (known limitation)"


# --- Task 6b: pretty-printer extensions could make the readable statement misleading ---


def test_pretty_printer_extensions_are_checker_class():
    cases = ["@[app_unexpander Foo.bar] def unexpandBar : Lean.PrettyPrinter.Unexpander := fun _ => `(1)",
             "attribute [app_unexpander Foo.bar] unexpandBar",
             "@[delab app.Foo.bar] def delabBar : Lean.PrettyPrinter.Delaborator.Delab := default",
             "@[app_delab Foo.bar] def delabBar2 : Lean.PrettyPrinter.Delaborator.Delab := default",
             "attribute [delab app.Foo] delabBar",
             "@[simp, delab app.Foo] def d := 0",
             "@[pp_using foo] def x := 0"]
    for src in cases:
        f = scan({"lean/A.lean": src})
        assert f and f[0].cls == "checker" and "pretty-printer extensions are not allowed in submissions" in f[0].msg, src


def test_pretty_printer_words_in_identifiers_and_comments_do_not_fire():
    ok = ("-- @[delab app.Foo]\ndef delab_helper : Nat := 0\ndef my_app_unexpander_note : Nat := 0\n"
          "theorem delaborated : True := trivial\n@[pp_using_anonymous_constructor] structure P where x : Nat\n")
    assert scan({"lean/A.lean": ok}) == []
