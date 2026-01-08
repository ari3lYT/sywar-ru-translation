extends SceneTree

const SCENE_PATH := "res://.godot/exported/133200997/export-609f762188a68253d349ec58c4f3a8d3-game.scn"

const MAP := {
    "wait": "подождать",
    "cry": "плакать",
    "reconsider": "передумать",
    "die": "умереть",
    "call 911": "позвонить 112",
    "shoot yourself": "застрелиться",
    "take control": "взять контроль",
    "call family": "позвонить семье",
    "leave a note": "оставить записку",
    "call a hotline": "позвонить на горячую линию",
    "im shaking, im trying to hold still": "я дрожу и пытаюсь не шевелиться",
    "im about to vomit": "меня сейчас стошнит",
    "im trying to cry but i cant": "пытаюсь заплакать, но не могу",
    "im trying to hold still": "пытаюсь не шевелиться",
    "im scared": "мне страшно",
    "i dont want to die": "я не хочу умирать",
    "there is nothing left to do": "больше ничего не осталось",
    "i wish i could be someone else, i want to crawl out of my skin": "хочу быть другим человеком, хочется вылезти из собственной кожи",
    "im doing the only thing i can do": "я делаю единственное, что могу",
    "im not going to do that, the thought makes me sick": "я не буду этого делать, меня тошнит от одной мысли",
    "...im sorry": "...прости",
    "...im so sorry": "...мне так жаль",
    "god damn it": "черт возьми",
    "my hands are shaking and i cant breathe": "руки дрожат, я не могу дышать",
    "i dont want to write a note": "я не хочу оставлять записку",
    "im freezing, i feel cold": "меня знобит, мне холодно",
    "my hands are sweaty and shaking but im going to try": "руки потные и дрожат, но я попробую",
    "...please pick up": "...пожалуйста, возьми",
    "they're not picking up": "они не берут трубку",
    "i feel sick": "мне плохо",
    "i feel nauseous": "меня тошнит",
    "... is this really it?": "... это правда всё?",
    "WAIT I": "ПОДОЖДИ, Я",
    "IM NOT READY": "Я НЕ ГОТОВА",
    "im not ready yet": "я ещё не готова",
    "im trying to breathe, im sweating": "пытаюсь дышать, вся в поту",
    "my heart is beating so fast, it hurts": "сердце так быстро бьётся, что больно",
    "i cant breathe": "я не могу дышать",
    "i dont feel so good": "мне совсем нехорошо",
    "this isnt an emergency!": "это не экстренный случай!",
    "this isnt an emergency... im not hurt!": "это не экстренный случай... я не ранена!",
    "i've disengaged the safety": "я сняла предохранитель",
    "the rifle tastes like iron": "винтовка на вкус как железо",
    "its probably better to get it over with quickly, right?": "наверное, лучше покончить с этим быстро, да?",
    "hold [pulse freq=3.8 color=#fcba03 ease=-2.0]space[/pulse] to": "держи [pulse freq=3.8 color=#fcba03 ease=-2.0]space[/pulse], чтобы",
    "SQUEEZE THE TRIGGER": "НАЖМИ НА СПУСК",
    "the rifle is a lot heavier than i imagined": "винтовка куда тяжелее, чем я представляла",
    "NAME: Frida Andersson": "ИМЯ: Фрида Андерссон",
    "AGE: 15y": "ВОЗРАСТ: 15",
    "GENDER: Female": "ПОЛ: женский",
    "CAUSE OF DEATH: Self inflicted gunshot wound": "ПРИЧИНА СМЕРТИ: огнестрельное ранение",
    "DATE OF BIRTH: 14th November 2005": "ДАТА РОЖДЕНИЯ: 14 ноября 2005",
    "DATE OF DEATH: 29th December 2020": "ДАТА СМЕРТИ: 29 декабря 2020",
    "ALCOHOL: 0.000% blood alcohol level": "АЛКОГОЛЬ: 0,000% в крови",
    "NARCOTICS: Lab analysis yielded no traces of narcotics": "НАРКОТИКИ: лаборатория не выявила следов",
    "ACCIDENT: Death unlikely to be accidental": "НЕСЧАСТНЫЙ СЛУЧАЙ: маловероятно",
    "LOCATION OF DEATH: Private residence": "МЕСТО СМЕРТИ: частный дом",
    "NATIONALITY: Swedish": "ГРАЖДАНСТВО: Швеция",
    "PERSONAL NUMBER: 20051114-8502": "ЛИЧНЫЙ НОМЕР: 20051114-8502",
    "PRIMARY WOUND: Fatal brain injury, .207 caliber": "ОСНОВНОЕ РАНЕНИЕ: смертельная травма мозга, калибр .207",
    "NOTES: Rifle belonged to girl's father.\nHe was first to arrive on scene and alert emergency services.": "ПРИМЕЧАНИЯ: винтовка принадлежала отцу девочки.\nОн первым прибыл на место и вызвал экстренные службы.",
    "[center][pulse freq=0.5 color=#ffffff80]this game contains flashing images, and depicts a suicide in great detail. be warned": "[center][pulse freq=0.5 color=#ffffff80]в игре есть мигающие изображения и подробно показан суицид. будьте осторожны",
    "[right]esc to quit\nF5 decreases volume\nF6 increases volume\nF11 toggles fullscreen\npress [pulse freq=1.5 color=#fcba03 ease=-2.0]space[/pulse] to begin": "[right]esc — выход\nF5 тише\nF6 громче\nF11 полный экран\nнажми [pulse freq=1.5 color=#fcba03 ease=-2.0]space[/pulse], чтобы начать",
}

var visited := {}

func replace_in_variant(value):
    var t := typeof(value)
    if t == TYPE_STRING:
        if MAP.has(value):
            return MAP[value]
        return value
    if t == TYPE_STRING_NAME:
        var s = String(value)
        if MAP.has(s):
            return StringName(MAP[s])
        return value
    if t == TYPE_ARRAY:
        var arr = value
        var changed = false
        for i in range(arr.size()):
            var v2 = replace_in_variant(arr[i])
            if v2 != arr[i]:
                arr[i] = v2
                changed = true
        return arr if changed else value
    if t == TYPE_DICTIONARY:
        var dict = value
        var changed_d = false
        for k in dict.keys():
            var v3 = replace_in_variant(dict[k])
            if v3 != dict[k]:
                dict[k] = v3
                changed_d = true
        return dict if changed_d else value
    if value is Object:
        _replace_in_object(value)
    return value

func _replace_in_object(obj):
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
            if MAP.has(String(val)):
                obj.set(name, MAP[String(val)])
        elif ptype == TYPE_ARRAY or ptype == TYPE_DICTIONARY:
            var val = obj.get(name)
            var new_val = replace_in_variant(val)
            if new_val != val:
                obj.set(name, new_val)
        elif ptype == TYPE_OBJECT:
            var val = obj.get(name)
            if val is Object:
                _replace_in_object(val)

    if obj is Node:
        for child in obj.get_children():
            _replace_in_object(child)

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
    var res = ResourceLoader.load(SCENE_PATH)
    if res == null:
        push_error("Failed to load scene: %s" % SCENE_PATH)
        quit(1)
        return
    var inst = res.instantiate()
    _replace_in_object(inst)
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

    print("Replaced strings and saved.")
    quit(0)
