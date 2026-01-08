extends Node

const MAP := {
    "... is this really it?": "... это правда всё?",
    "… is this really it?": "… это правда всё?",
    "IM NOT READY": "Я НЕ ГОТОВА",
    "WAIT I": "ПОДОЖДИ, Я",
}

var _last_text := {}
var _accum := 0.0

func _process(delta: float) -> void:
    _accum += delta
    if _accum < 0.2:
        return
    _accum = 0.0
    _scan(get_tree().get_root())

func _scan(node: Node) -> void:
    if node is Label:
        _maybe_replace_label(node)
    elif node is RichTextLabel:
        _maybe_replace_rich(node)

    for child in node.get_children():
        _scan(child)

func _maybe_replace_label(node: Label) -> void:
    var t := node.text
    var id := node.get_instance_id()
    if _last_text.get(id, null) == t:
        return
    _last_text[id] = t
    if MAP.has(t):
        node.text = MAP[t]

func _maybe_replace_rich(node: RichTextLabel) -> void:
    var t := node.text
    var id := node.get_instance_id()
    if _last_text.get(id, null) == t:
        return
    _last_text[id] = t
    if MAP.has(t):
        node.text = MAP[t]
