extends SceneTree

var failed := false

func check(actual: Variant, expected: Variant, label: String) -> void:
    if actual != expected:
        failed = true
        push_error("%s: expected %s, got %s" % [label, expected, actual])

func _initialize() -> void:
    if not ClassDB.class_exists("StatecraftBridge"):
        push_error("StatecraftBridge was not registered")
        quit(1)
        return
    var args := OS.get_cmdline_user_args()
    if args.size() != 1:
        quit(1)
        return
    var path: String = args[0]
    if FileAccess.file_exists(path):
        push_error("fresh lab database required")
        quit(1)
        return
    var bridge = ClassDB.instantiate("StatecraftBridge")
    check(bridge.project("w"), "ERR", "closed projection")
    check(bridge.open_lab(path), "OK", "open")
    check(bridge.create_world("w"), "OK", "world")
    check(bridge.create_world("other"), "OK", "other world")
    for cmd in [["later", 2, 0, 9], ["second", 1, 0, 3], ["first", 1, -1, 7], ["denied", 1, 1, -20]]:
        check(bridge.submit("w", cmd[0], cmd[1], cmd[2], cmd[3]), "OK", "submit")
    check(bridge.submit("other", "first", 1, 0, 5), "OK", "isolated id")
    check(bridge.submit("w", "first", 1, -1, 7), "ERR", "duplicate")
    check(bridge.advance_to("w", 2), "ERR", "skip")
    check(bridge.advance_to("w", 1), "OK", "advance")
    check(bridge.execute("w", "second"), "ERR", "priority")
    var initial: String = bridge.project("w")
    print("STATECRAFT_SNAPSHOT ", initial)
    check(bridge.execute("w", "first"), "APPLIED", "first")
    check(bridge.execute("w", "first"), "REPLAY", "replay")
    check(bridge.execute("w", "second"), "APPLIED", "second")
    check(bridge.execute("w", "denied"), "REJECTED", "business refusal")
    check(bridge.execute("w", "denied"), "REPLAY_REJECTED", "refusal replay")
    check(bridge.advance_to("w", 2), "OK", "advance")
    check(bridge.execute("w", "later"), "APPLIED", "later")
    check(bridge.advance_to("other", 1), "OK", "advance other")
    check(bridge.execute("other", "first"), "APPLIED", "other command")
    var final_w: String = bridge.project("w")
    var final_other: String = bridge.project("other")
    print("STATECRAFT_SNAPSHOT ", final_w)
    print("STATECRAFT_SNAPSHOT ", final_other)
    bridge.close_lab()
    check(bridge.open_lab(path), "OK", "reopen")
    check(bridge.project("w"), final_w, "persistent w")
    check(bridge.project("other"), final_other, "persistent other")
    check(bridge.execute("w", "first"), "REPLAY", "persistent receipt")
    var start := Time.get_ticks_usec()
    for i in range(1000):
        check(bridge.project("w"), final_w, "stable projection")
    print("STATECRAFT_PROJECTION_1000_US ", Time.get_ticks_usec() - start)
    bridge.close_lab()
    bridge = null
    quit(1 if failed else 0)
