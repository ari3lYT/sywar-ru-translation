extends SceneTree

const SCENE_PATH := "res://.godot/exported/133200997/export-609f762188a68253d349ec58c4f3a8d3-game.scn"

var visited := {}

func parse_csv_line(line: String) -> Array:
    var res: Array = []
    var cur := ""
    var in_quotes := false
    var i := 0
    while i < line.length():
        var ch := line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < line.length() and line[i + 1] == '"':
                    cur += '"'
                    i += 1
                else:
                    in_quotes = false
            else:
                cur += ch
        else:
            if ch == '"':
                in_quotes = true
            elif ch == ',':
                res.append(cur)
                cur = ""
            else:
                cur += ch
        i += 1
    res.append(cur)
    return res

func load_map(csv_path: String) -> Dictionary:
    var f := FileAccess.open(csv_path, FileAccess.READ)
    if f == null:
        push_error("Failed to open CSV: %s" % csv_path)
        return {}
    var header := ""
    if not f.eof_reached():
        header = f.get_line()
    if header.begins_with("\ufeff"):
        header = header.substr(1)
    var cols := parse_csv_line(header)
    var idx_original := cols.find("original")
    var idx_translation := cols.find("translation")
    if idx_original == -1 or idx_translation == -1:
        push_error("CSV missing required columns: original, translation")
        return {}

    var map := {}
    while not f.eof_reached():
        var line := f.get_line()
        if line == "":
            continue
        var fields := parse_csv_line(line)
        if fields.size() <= max(idx_original, idx_translation):
            continue
        var orig = fields[idx_original]
        var trans = fields[idx_translation]
        if trans.strip_edges() == "":
            continue
        if orig in ["bezier", "times", "points", "handle_modes"]:
            continue
        if orig.begins_with("choice") or orig in ["null", "end", "update", "value", "values", "variants", "nodes", "node_paths", "node_count", "names", "conns", "conn_count", "transitions", "version", "fade_in", "RESET", "Master"]:
            continue
        map[orig] = trans
    return map

func replace_in_variant(value, map: Dictionary):
    var t = typeof(value)
    if t == TYPE_STRING:
        if map.has(value):
            return map[value]
        return value
    if t == TYPE_STRING_NAME:
        var s = String(value)
        if map.has(s):
            return StringName(map[s])
        return value
    if t == TYPE_ARRAY:
        var arr = value
        var changed = false
        for i in range(arr.size()):
            var v2 = replace_in_variant(arr[i], map)
            if v2 != arr[i]:
                arr[i] = v2
                changed = true
        return arr if changed else value
    if t == TYPE_DICTIONARY:
        var dict = value
        var changed_d = false
        for k in dict.keys():
            var v3 = replace_in_variant(dict[k], map)
            if v3 != dict[k]:
                dict[k] = v3
                changed_d = true
        return dict if changed_d else value
    if value is Object:
        _replace_in_object(value, map)
    return value

func _replace_in_object(obj, map: Dictionary) -> void:
    if obj == null:
        return
    var id = obj.get_instance_id()
    if visited.has(id):
        return
    visited[id] = true

    for prop in obj.get_property_list():
        var name = prop.get("name", "")
        if name == "script":
            continue
        var ptype = int(prop.get("type", TYPE_NIL))
        if ptype == TYPE_STRING or ptype == TYPE_STRING_NAME:
            var val = obj.get(name)
            if map.has(String(val)):
                obj.set(name, map[String(val)])
        elif ptype == TYPE_ARRAY or ptype == TYPE_DICTIONARY:
            var val = obj.get(name)
            var new_val = replace_in_variant(val, map)
            if new_val != val:
                obj.set(name, new_val)
        elif ptype == TYPE_OBJECT:
            var val = obj.get(name)
            if val is Object:
                _replace_in_object(val, map)

    if obj is Node:
        for child in obj.get_children():
            _replace_in_object(child, map)

func _fix_animation_players(node: Node) -> void:
    if node is AnimationPlayer:
        var anims = node.get_animation_list()
        if anims.size() == 0:
            var dummy = Animation.new()
            dummy.length = 0.1
            node.add_animation("_dummy", dummy)
            anims = node.get_animation_list()
        if node.current_animation == "" and anims.size() > 0:
            node.current_animation = anims[0]
    for child in node.get_children():
        _fix_animation_players(child)

func _fix_logo_font(node: Node, font: Font) -> void:
    var has_logo = false
    if node.has_method("get_text"):
        var t = node.get_text()
        if typeof(t) == TYPE_STRING and (t.find("a GaMe bY") != -1 or t.find("(-4-n-n-A") != -1):
            has_logo = true
    if not has_logo and node.has_method("get_bbcode"):
        var b = node.get_bbcode()
        if typeof(b) == TYPE_STRING and (b.find("a GaMe bY") != -1 or b.find("(-4-n-n-A") != -1):
            has_logo = true
    if has_logo and font != null:
        if node is RichTextLabel:
            node.add_theme_font_override("normal_font", font)
        elif node is Label:
            node.add_theme_font_override("font", font)
    for child in node.get_children():
        _fix_logo_font(child, font)

func _initialize():
    var args = OS.get_cmdline_user_args()
    var csv_path := ""
    for i in range(args.size()):
        if args[i] == "--csv" and i + 1 < args.size():
            csv_path = args[i + 1]
            break
    if csv_path == "":
        push_error("Missing --csv argument")
        quit(1)
        return

    var map = load_map(csv_path)
    if map.is_empty():
        push_error("No translations loaded from CSV")
        quit(1)
        return

    var res = ResourceLoader.load(SCENE_PATH)
    if res == null:
        push_error("Failed to load scene: %s" % SCENE_PATH)
        quit(1)
        return
    var inst = res.instantiate()
    _replace_in_object(inst, map)
    _fix_animation_players(inst)
    var logo_font = ResourceLoader.load("res://fonts/XanhMono-Regular.ttf")
    _fix_logo_font(inst, logo_font)
    var rt_script = ResourceLoader.load("res://scripts/translation_runtime.gd")
    if rt_script != null:
        var rt = Node.new()
        rt.set_script(rt_script)
        rt.name = "TranslationRuntime"
        inst.add_child(rt)

    var packed = PackedScene.new()
    var pack_err = packed.pack(inst)
    if pack_err != OK:
        push_error("Failed to pack scene, error: %s" % str(pack_err))
        quit(1)
        return

    var save_err = ResourceSaver.save(packed, SCENE_PATH)
    if save_err != OK:
        push_error("Failed to save scene: %s" % str(save_err))
        quit(1)
        return

    print("Applied CSV translations and saved.")
    quit(0)
